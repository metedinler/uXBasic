"""YAPILDI olmayan kayıtların numara + durum + kısa başlık + etkilenen alanı (gruplama için)."""
import re, sys
t = open(sys.argv[1], encoding="utf-8", errors="replace").read()
heads = list(re.finditer(r"^## (S-\d+[A-Za-z-]*)\s*[—-]?\s*(.*)$", t, re.M))
out = []
for i, h in enumerate(heads):
    body = t[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(t)]
    m = re.search(r"\*\*Durum:\*\*\s*`?([A-ZÇĞİÖŞÜ_-]+)", body)
    d = m.group(1) if m else "BELIRSIZ"
    if d.startswith(("YAPILDI", "KAPAN", "COZ", "KARAR-VERILDI", "SORUN-DEGIL", "DUZELTILDI", "KOPYA")):
        continue
    et = re.search(r"\*\*Etkilenen:\*\*\s*([^·\n]{0,60})", body)
    out.append(f"{h.group(1)}\t{d[:12]}\t{h.group(2)[:90]}\t{et.group(1).strip() if et else ''}")
open(sys.argv[2], "w", encoding="utf-8").write("\n".join(out))
print(len(out))
