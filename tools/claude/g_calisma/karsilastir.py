"""Duşen programları iki adayla koşar, sonucu (GECTI/KALDI) karşılaştırır."""
import json, os, subprocess, sys, glob, concurrent.futures as cf

root, listf, old, new, rt = sys.argv[1:6]
progs = [l.strip() for l in open(listf, encoding="utf-8-sig") if l.strip()]


def koş(exe, prog):
    p = subprocess.run([sys.executable, "tools/test_arayuzu/uxb_test_arayuzu.py", "--uxb", exe, "--runtime", rt,
                        "program", prog, "--motorlar", "MIR,x64,JS,WASM"], cwd=root, capture_output=True, timeout=900)
    t = (p.stdout + p.stderr).decode("utf-8", "replace")
    out = {}
    for line in t.splitlines():
        if line.startswith("--- "):
            parts = line.split()
            out[parts[1]] = parts[2]
    return out


def iş(prog):
    return prog, koş(old, prog), koş(new, prog)


rows = []
with cf.ThreadPoolExecutor(max_workers=3) as ex:
    for prog, o, n in ex.map(iş, progs):
        for m in ("MIR", "x64", "JS", "WASM"):
            if n.get(m) == "KALDI":
                rows.append((os.path.basename(prog), m, o.get(m, "?"), n.get(m)))
yeni = [r for r in rows if r[2] != "KALDI"]
print(f"yeni-kaldi={len(rows)} gerileme={len(yeni)}")
for r in yeni:
    print("  GERILEME", *r)
eski = {}
for r in rows:
    if r[2] == "KALDI":
        eski[r[0]] = eski.get(r[0], []) + [r[1]]
for k, v in eski.items():
    print("  ONCEDEN", k, ",".join(v))
