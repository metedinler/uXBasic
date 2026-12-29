"""SORUN_TAKIP durum sayımı + belgelerdeki ◇ HEDEF işaretleri."""
import os, re, sys, collections

root = sys.argv[1]
st = open(os.path.join(root, "ai_koordinasyon", "SORUN_TAKIP.md"), encoding="utf-8", errors="replace").read()
heads = list(re.finditer(r"^## (S-\d+[A-Za-z-]*)\b.*$", st, re.M))
durum = collections.Counter()
acik = []
bugun = collections.Counter()
for i, h in enumerate(heads):
    body = st[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(st)]
    m = re.search(r"\*\*Durum:\*\*\s*`?([A-ZÇĞİÖŞÜ_-]+)", body)
    d = m.group(1) if m else "BELIRSIZ"
    if d.startswith("KAPAN") or d.startswith("COZ"):
        d = "YAPILDI"
    durum[d] += 1
    if d not in ("YAPILDI",):
        acik.append((h.group(1), d, h.group(0)[3:110]))
    if "2026-12-2" in body[:400]:
        bugun[d] += 1
print("kayit_sayisi", len(heads))
for k, v in durum.most_common():
    print(f"  {k:16s} {v}")
print("aralik_20_29_bulunan", dict(bugun))
hedef = collections.Counter()
for base in ("docs", "doc", "ai_koordinasyon"):
    for dp, _, fns in os.walk(os.path.join(root, base)):
        for fn in fns:
            if fn.endswith(".md"):
                p = os.path.join(dp, fn)
                try:
                    n = open(p, encoding="utf-8", errors="replace").read().count("◇ HEDEF")
                except OSError:
                    continue
                if n:
                    hedef[os.path.relpath(p, root)] = n
print("hedef_belge", len(hedef), "hedef_isaret", sum(hedef.values()))
for k, v in hedef.most_common(12):
    print(f"  {v:4d} {k}")
with open(os.path.join(root, "reports", "durum_sayim_20261229.txt"), "w", encoding="utf-8") as f:
    for a in acik:
        f.write("\t".join(a) + "\n")
print("acik_liste reports/durum_sayim_20261229.txt", len(acik))
