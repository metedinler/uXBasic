"""R2 v5 madde 6: AND/OR/XOR sozcuklerinin tamsayi (maske) kullanim envanteri.

Her .uxb dosyasini aday derleyiciyle `sem` asamasina kadar derler ve UXB_WORDOP_INTEGER
tanisini veren yerleri listeler. Cikti: JSON + okunur ozet.
"""
import concurrent.futures as cf
import json
import os
import re
import subprocess
import sys

root, exe, out = sys.argv[1], sys.argv[2], sys.argv[3]
dirs = ["tests", "examples", "docs", "xtestx"]
files = []
for d in dirs:
    base = os.path.join(root, d)
    for dp, _, fns in os.walk(base):
        for fn in fns:
            if fn.lower().endswith(".uxb"):
                files.append(os.path.join(dp, fn))

pat = re.compile(r"UXB_WORDOP_INTEGER[^\r\n]*")
loc = re.compile(r"\[(\d+):(\d+)\]|line[ =:]+(\d+)", re.I)


def run(path):
    try:
        p = subprocess.run([exe, "sem", path], cwd=root, capture_output=True, timeout=60)
        text = (p.stdout + p.stderr).decode("utf-8", "replace")
    except subprocess.TimeoutExpired:
        return path, None, "timeout"
    m = pat.search(text)
    if not m:
        return path, None, None
    line = ""
    for mm in loc.finditer(text):
        line = mm.group(1) or mm.group(3) or ""
        if line:
            break
    return path, line, m.group(0)


hits = []
with cf.ThreadPoolExecutor(max_workers=8) as ex:
    for path, line, msg in ex.map(run, files):
        if msg and msg != "timeout":
            hits.append({"file": os.path.relpath(path, root), "line": line, "message": msg})
by_dir = {}
for h in hits:
    top = h["file"].split(os.sep)[0] + os.sep + (h["file"].split(os.sep)[1] if os.sep in h["file"] else "")
    by_dir[top] = by_dir.get(top, 0) + 1
with open(out, "w", encoding="utf-8") as f:
    json.dump({"scanned": len(files), "hits": hits, "by_dir": by_dir}, f, ensure_ascii=False, indent=1)
print(f"tarandi={len(files)} etkilenen={len(hits)}")
for k, v in sorted(by_dir.items(), key=lambda kv: -kv[1]):
    print(f"  {v:4d}  {k}")
