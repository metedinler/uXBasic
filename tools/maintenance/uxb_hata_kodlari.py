"""uXBasic hata kodu envanteri ve iki dilli katalog denetimi (S-771).

Kaynakta (`src/**/*.fbs`) metin sabiti olarak geçen tanı kodlarını (`"UXB_XXX: ..."`, `"UXB_XXX"`,
`"E.0300"`) toplar ve tek katalog dosyası `i18n/hata_katalogu.csv` (`kod;sinif;en;tr`) ile karşılaştırır.

Kullanım:
  python tools/maintenance/uxb_hata_kodlari.py                 # özet + eksik kodlar (ilk geçtiği yer, örnek metin)
  python tools/maintenance/uxb_hata_kodlari.py --json reports/hata_kodlari.json
  python tools/maintenance/uxb_hata_kodlari.py --denetle       # eksik kod, boş çeviri ya da yinelenen kayıt varsa çıkış 1
Yalnız standart kütüphane kullanır; derleyiciye dokunmaz.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "i18n" / "hata_katalogu.csv"
CODE_LITERAL = re.compile(r'"((?:UXB_[A-Z0-9_]{3,})|(?:E\.\d{4}))(?::\s*([^"]{0,120}))?"')
# Kod olmayan, aynı biçimdeki sabitler: ortam değişkenleri ve sabit/tür adları.
NOT_DIAGNOSTIC = re.compile(r"^UXB_(HOME|TOOLS_JSON|NATIVE_RUNTIME_DIR|RUNTIME_DIR|ROOT|TEST_\w+|ENV_\w+|DEBUG\w*|TRACE\w*"
                            r"|CC|CXX|ASM|LINK|CC_PATH|CXX_PATH|ASM_PATH|LINK_PATH|TARGET_ARCH|WAT2WASM"  # build_all ortam değişkenleri
                            r"|FFI_ALLOWLIST_V1|NATIVE_INTERP_CALLBACKS)$")  # biçim/özellik etiketleri


def read_catalog(path: Path):
    entries, problems = {}, []
    if not path.exists():
        return entries, [f"katalog yok: {path}"]
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        text = line.strip()
        if not text or text.startswith("#") or text.lower().startswith("code;") or text.lower().startswith("kod;"):
            continue
        fields = [x.strip() for x in text.split(";")]
        if len(fields) != 4:
            problems.append(f"{path.name}:{number}: 4 alan beklenir (kod;sinif;en;tr), {len(fields)} var")
            continue
        code, cls, en, tr = fields
        if code in entries:
            problems.append(f"{path.name}:{number}: {code} yineleniyor (ilk: satir {entries[code]['line']})")
        if not en or not tr:
            problems.append(f"{path.name}:{number}: {code} icin en/tr bos")
        entries[code] = {"class": cls, "en": en, "tr": tr, "line": number}
    return entries, problems


def scan_source():
    found = {}
    for p in sorted((ROOT / "src").rglob("*.fbs")):
        for number, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            stripped = line.lstrip()
            if stripped.startswith("'"):
                continue
            for m in CODE_LITERAL.finditer(line):
                code = m[1]
                if NOT_DIAGNOSTIC.match(code):
                    continue
                item = found.setdefault(code, {"count": 0, "first": f"{p.relative_to(ROOT).as_posix()}:{number}",
                                                "example": (m[2] or "").strip()})
                item["count"] += 1
                if not item["example"] and m[2]:
                    item["example"] = m[2].strip()
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--json", help="sonucu bu JSON dosyasına yaz")
    parser.add_argument("--denetle", action="store_true", help="eksik/boş/yinelenen varsa çıkış 1")
    parser.add_argument("--katalog", default=str(CATALOG))
    args = parser.parse_args()
    catalog, problems = read_catalog(Path(args.katalog))
    found = scan_source()
    missing = sorted(c for c in found if c not in catalog)
    unused = sorted(c for c in catalog if c not in found)
    print(f"kaynakta kod: {len(found)}  katalogda: {len(catalog)}  eksik: {len(missing)}  "
          f"kaynakta gecmeyen katalog kaydi: {len(unused)}  katalog sorunu: {len(problems)}")
    for p in problems:
        print("  SORUN", p)
    for code in missing:
        f = found[code]
        print(f"  EKSIK {code}  ({f['count']}x, {f['first']})  {f['example']}")
    if args.json:
        out = Path(args.json)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps({"schema": "uxb.error_code_inventory.v1", "catalog": str(Path(args.katalog)),
                                   "source_codes": found, "missing": missing, "catalog_only": unused,
                                   "catalog_problems": problems}, ensure_ascii=False, indent=1), encoding="utf-8")
    if args.denetle and (missing or problems):
        sys.exit(1)


if __name__ == "__main__":
    main()
