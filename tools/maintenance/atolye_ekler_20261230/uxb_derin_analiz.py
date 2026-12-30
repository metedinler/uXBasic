#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
uXBasic run klasörü derin analiz aracı.

Bu sürüm, eski uxbrarp.py betiğinin Türkçeleştirilmiş ve yol bağımlılığı azaltılmış hâlidir.
Çıktılar varsayılan olarak kısa bir yola yazılır:

    reports/uxbrarp/

Kısa kullanım:
    python uxb_derin_analiz.py
    python uxb_derin_analiz.py -r runs
    python uxb_derin_analiz.py -r "C:\\UXBc\\uxb\\_work\\projects\\default\\runs"
    python uxb_derin_analiz.py -r runs -o reports\\uxbrarp
    python uxb_derin_analiz.py --help
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

SURUM = "2026.06.06-tr"

KATMAN_ADLARI = ["ast_interpreter", "mir_interpreter", "x64_ast_asm", "mir_x64_asm"]

ANAHTAR_KELIMELER = [
    "PRINT", "INPUT", "DIM", "CONST", "IF", "THEN", "ELSE", "END IF", "SELECT", "CASE",
    "FOR", "NEXT", "DO", "LOOP", "EXIT", "EXIT IF", "EXIT FOR", "EXIT DO", "FOR EACH", "DO EACH",
    "TYPE", "END TYPE", "CLASS", "END CLASS", "INTERFACE", "END INTERFACE", "METHOD",
    "FUNCTION", "END FUNCTION", "RETURN", "CALL", "DLL", "API", "IMPORT", "INLINE", "END INLINE",
    "VARPTR", "OFFSETOF", "POKEB", "POKEW", "POKED", "POKES", "PEEKB", "PEEKW", "PEEKD", "PEEKS",
    "MEMFILLB", "MEMFILLW", "MEMFILLD", "MEMCOPYB", "MEMCOPYW", "MEMCOPYD",
    "RANDOMIZE", "TIMER", "RND", "SLEEP", "GETTICKCOUNT", "DICT", "DICTSET", "DICTGET",
    "NAMESPACE", "MODULE", "ALIAS", "MAIN", "END MAIN", "ASSERT", "REDIM", "PRESERVE",
    "LEN", "INT", "SIN", "COS", "TAN", "EXP", "LOG", "SQR", "ABS", "FIX", "CINT", "CLNG", "CSNG", "CDBL",
    "%%DEFINE", "%%IF", "%%ELSE", "%%ENDIF",
]

OZELLIK_HARITASI = {
    "basic_print_dim": ["PRINT", "DIM", "CONST"],
    "string_len": ["LEN"],
    "float_f64_int": ["F64", "INT"],
    "boolean_compare": ["BOOLEAN", ">", "<", "="],
    "ffi_call_dll_api": ["CALL", "DLL", "API", "IMPORT", "INLINE"],
    "preprocess_meta": ["%%DEFINE", "%%IF", "%%ELSE", "%%ENDIF"],
    "assert_error_guard": ["ASSERT"],
    "dict_collection": ["DICT", "DICTSET", "DICTGET"],
    "type_offset": ["TYPE", "OFFSETOF"],
    "function_recursion": ["FUNCTION", "RETURN"],
    "control_if_select": ["IF", "SELECT", "CASE", "EXIT IF"],
    "loop_for_do": ["FOR", "DO", "EXIT FOR", "EXIT DO"],
    "each_loop": ["FOR EACH", "DO EACH"],
    "array_redim": ["REDIM", "PRESERVE"],
    "memory_intrinsics": ["VARPTR", "POKE", "PEEK", "MEMFILL", "MEMCOPY"],
    "time_random": ["RANDOMIZE", "TIMER", "RND"],
    "namespace_module_alias": ["NAMESPACE", "MODULE", "ALIAS"],
    "class_interface": ["CLASS", "INTERFACE", "METHOD"],
    "math_intrinsics": ["SIN", "COS", "TAN", "EXP", "LOG", "SQR", "ABS"],
    "windows_kernel": ["SLEEP", "GetTickCount", "kernel32"],
    "test_harness_input": ["test harness", "run_"],
}

OZELLIK_TR = {
    "basic_print_dim": "Temel PRINT / DIM / CONST",
    "string_len": "Metin uzunluğu LEN",
    "float_f64_int": "Ondalıklı / F64 / INT",
    "boolean_compare": "Boolean ve karşılaştırma",
    "ffi_call_dll_api": "DLL / API / CALL / IMPORT / INLINE",
    "preprocess_meta": "Ön işlemci meta komutları",
    "assert_error_guard": "ASSERT ve hata koruması",
    "dict_collection": "DICT koleksiyonları",
    "type_offset": "TYPE ve OFFSETOF",
    "function_recursion": "FUNCTION / RETURN / özyineleme",
    "control_if_select": "IF / SELECT / CASE kontrol akışı",
    "loop_for_do": "FOR / DO döngüleri",
    "each_loop": "FOR EACH / DO EACH döngüleri",
    "array_redim": "Dizi REDIM / PRESERVE",
    "memory_intrinsics": "Bellek komutları PEEK / POKE / MEMCOPY",
    "time_random": "Zaman ve rastgelelik",
    "namespace_module_alias": "NAMESPACE / MODULE / ALIAS",
    "class_interface": "CLASS / INTERFACE / METHOD",
    "math_intrinsics": "Matematik fonksiyonları",
    "windows_kernel": "Windows kernel çağrıları",
    "test_harness_input": "Test harness kaynak girişi",
    "basic_unknown": "Tanımsız / temel özellik",
}

KIRILMA_TR = {
    "SOURCE_LOAD": "Kaynak yükleme",
    "AST_INTERPRETER": "AST yorumlayıcı",
    "MIR_INTERPRETER": "MIR yorumlayıcı",
    "INTERPRETER_SEMANTIC_MISMATCH": "AST-MIR anlam / çıktı uyuşmazlığı",
    "X64_AST_CODEGEN": "x64 AST kod üretimi",
    "MIR_X64_USER_FUNCTION_CALL": "MIR x64 kullanıcı fonksiyonu çağrısı",
    "MIR_X64_CODEGEN": "MIR x64 kod üretimi",
    "MIR_X64_ASM_OR_TOOLCHAIN": "MIR x64 assembler / araç zinciri",
    "PASS_ALL_OBSERVED": "Gözlenen tüm katmanlar geçti",
    "RUNNER_REPORT_MISSING": "Runner raporu yok",
    "JSON_READ_ERROR": "JSON okuma hatası",
}

DURUM_TR = {
    "PASS": "GEÇTİ",
    "FAIL": "BAŞARISIZ",
    "MISSING": "EKSİK",
    "NO_REPORT": "RAPOR_YOK",
    "ERROR": "HATA",
    None: "YOK",
}

CALISMA_ALANLARI = [
    "calisma_id", "kaynak_dosya", "ozellikler", "ozellik_kodlari", "komutlar",
    "ast_durumu", "mir_durumu", "x64_ast_durumu", "mir_x64_durumu",
    "ast_rc", "mir_rc", "x64_ast_rc", "mir_x64_rc",
    "ast_mir_esit", "ast_ciktisi", "mir_ciktisi",
    "kirilan_katman", "kirilan_katman_kodu", "sebep",
]

TEST_OZET_ALANLARI = [
    "kaynak_dosya", "calisma_sayisi", "ozellikler", "ast_gecen", "mir_gecen",
    "x64_ast_gecen", "mir_x64_gecen", "ast_mir_esit_degil_sayisi", "kirilan_katmanlar", "ornek_sebep",
]

OZELLIK_OZET_ALANLARI = [
    "ozellik_kodu", "ozellik", "calisma_sayisi", "benzersiz_test_sayisi",
    "ast_gecis_orani", "mir_gecis_orani", "x64_ast_gecis_orani", "mir_x64_gecis_orani",
    "ast_mir_uyusmazlik_sayisi", "en_cok_kirilan_katmanlar", "ornek_testler",
]

KATMAN_OZET_ALANLARI = [
    "kirilan_katman", "kirilan_katman_kodu", "calisma_sayisi", "benzersiz_test_sayisi", "ornek_testler", "ornek_sebep",
]

DURUM_PIVOT_ALANLARI = ["katman", "durum", "durum_kodu", "sayi", "oran"]


def oku_metin(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""
    except OSError:
        return ""


def oku_json(path: Path) -> tuple[dict[str, Any] | None, str]:
    try:
        return json.loads(oku_metin(path)), ""
    except Exception as exc:
        return None, f"JSON okunamadı: {exc}"


def guvenli_oran(pay: int, payda: int) -> float:
    if payda <= 0:
        return 0.0
    return round(pay / payda, 3)


def kisa_yol(path: Path, kok: Path | None = None) -> str:
    kok = kok or Path.cwd()
    try:
        return str(path.resolve().relative_to(kok.resolve()))
    except Exception:
        return str(path)


def durum_tr(durum: Any) -> str:
    return DURUM_TR.get(durum, str(durum))


def ozellik_tr(kod: str) -> str:
    return OZELLIK_TR.get(kod, kod)


def kirilma_tr(kod: str) -> str:
    return KIRILMA_TR.get(kod, kod)


def ozellikleri_bul(metin: str, dosya_adi: str) -> tuple[list[str], list[str]]:
    ust = metin.upper()
    ozellikler: set[str] = set()
    komutlar: set[str] = set()

    for kw in ANAHTAR_KELIMELER:
        kw_ust = kw.upper()
        if kw.startswith("%%"):
            if kw_ust in ust:
                komutlar.add(kw)
        elif " " in kw:
            if kw_ust in ust:
                komutlar.add(kw)
        else:
            if re.search(r"\b" + re.escape(kw_ust) + r"\b", ust):
                komutlar.add(kw)

    if re.search(r"\bPOKE[A-Z]?\b", ust):
        komutlar.add("POKE")
    if re.search(r"\bPEEK[A-Z]?\b", ust):
        komutlar.add("PEEK")
    if re.search(r"\bMEMFILL[A-Z]?\b", ust):
        komutlar.add("MEMFILL")
    if re.search(r"\bMEMCOPY[A-Z]?\b", ust):
        komutlar.add("MEMCOPY")

    dosya_kucuk = dosya_adi.lower()

    def ozellik_anahtari_var(anahtar: str) -> bool:
        # Komut olarak yakalanmışsa kesin eşleşmedir.
        if anahtar in komutlar:
            return True

        anahtar_kucuk = anahtar.lower()
        anahtar_ust = anahtar.upper()

        # Test adı bazı özellikleri doğrudan anlatabilir.
        if anahtar_kucuk and anahtar_kucuk in dosya_kucuk:
            return True

        # Operatörler kelime sınırıyla aranamaz.
        if anahtar in {">", "<", "="}:
            return anahtar in metin

        # %%DEFINE gibi meta komutlar ve boşluklu komutlar düz aranır.
        if anahtar.startswith("%%") or " " in anahtar:
            return anahtar_ust in ust

        # INT gibi kısa anahtarlar INTEGER içinde yanlış yakalanmasın diye kelime sınırı kullanılır.
        return bool(re.search(r"\b" + re.escape(anahtar_ust) + r"\b", ust))

    for ozellik, anahtarlar in OZELLIK_HARITASI.items():
        if any(ozellik_anahtari_var(anahtar) for anahtar in anahtarlar):
            ozellikler.add(ozellik)

    if not ozellikler:
        ozellikler.add("basic_unknown")

    return sorted(ozellikler), sorted(komutlar)


def log_hatalarini_bul(metin: str) -> list[str]:
    arananlar = [
        "ERROR:", "WARN:", "[WARN]", "FAILED", "BASARISIZ", "BAŞARISIZ", "HATA:",
        "PENDING", "NOT SUPPORTED", "NOT PRESENT", "CRASH", "EXCEPTION", "TRACEBACK",
    ]
    mesajlar: list[str] = []
    for parca in re.split(r"\s*\|\s*|\n", metin):
        parca = parca.strip()
        if not parca:
            continue
        if any(x in parca.upper() for x in arananlar):
            mesajlar.append(parca)

    gorulen: set[str] = set()
    tekil: list[str] = []
    for mesaj in mesajlar:
        if mesaj not in gorulen:
            gorulen.add(mesaj)
            tekil.append(mesaj)
    return tekil[:12]


def mir_x64_kullanici_cagrisi_sinifla(calisma_klasoru: Path, log_metin: str) -> str:
    eslesme = re.search(r"CALL target '([^']+)' not present", log_metin)
    if not eslesme:
        return ""

    hedef = eslesme.group(1).strip().upper()
    if not hedef:
        return ""

    mir_json = calisma_klasoru / "json" / "mir_full.json"
    if not mir_json.exists():
        return ""

    veri, hata = oku_json(mir_json)
    if hata or not veri:
        return ""

    fonksiyonlar = veri.get("module", {}).get("functions", [])
    adlar = {str(f.get("name", "")).strip().upper() for f in fonksiyonlar if isinstance(f, dict)}
    if hedef in adlar:
        return "MIR x64 kullanıcı fonksiyonu lowering eksik: " + hedef
    return ""


def hatayi_sinifla(calisma_klasoru: Path, kontroller: dict[str, dict[str, Any]], karsilastirma: dict[str, Any]) -> tuple[str, str]:
    loglar = {katman: oku_metin(calisma_klasoru / "logs" / f"{katman}.log") for katman in KATMAN_ADLARI}
    tum_log = "\n".join(loglar.values())

    if "Girdi test harness gibi gorunuyor" in tum_log:
        return "SOURCE_LOAD", "Kaynak test harness gibi görünüyor; gerçek .uxb/.bas kaynak çıkarılmalı."

    if kontroller.get("ast_interpreter", {}).get("status") not in (None, "PASS"):
        return "AST_INTERPRETER", "; ".join(log_hatalarini_bul(loglar["ast_interpreter"]))[:300]

    if kontroller.get("mir_interpreter", {}).get("status") not in (None, "PASS"):
        if "CALL arguman cozumlene" in loglar["mir_interpreter"]:
            eslesme = re.search(r"MIR:.*", loglar["mir_interpreter"])
            return "MIR_INTERPRETER", eslesme.group(0)[:250] if eslesme else "MIR CALL argüman çözümleme hatası"
        return "MIR_INTERPRETER", "; ".join(log_hatalarini_bul(loglar["mir_interpreter"]))[:300]

    if karsilastirma.get("ast_equals_mir") is False:
        return "INTERPRETER_SEMANTIC_MISMATCH", "AST ve MIR yorumlayıcıları PASS ama çıktı farklı."

    if kontroller.get("x64_ast_asm", {}).get("status") not in (None, "PASS"):
        sebep = "; ".join(log_hatalarini_bul(loglar["x64_ast_asm"]))[:300]
        return "X64_AST_CODEGEN", sebep or f"returncode={kontroller.get('x64_ast_asm', {}).get('returncode')}"

    if kontroller.get("mir_x64_asm", {}).get("status") not in (None, "PASS"):
        if "MIR x64 emitter" in loglar["mir_x64_asm"] or "MIR_X64_CODEGEN" in loglar["mir_x64_asm"]:
            user_call = mir_x64_kullanici_cagrisi_sinifla(calisma_klasoru, loglar["mir_x64_asm"])
            if user_call:
                return "MIR_X64_USER_FUNCTION_CALL", user_call
            return "MIR_X64_CODEGEN", "; ".join(log_hatalarini_bul(loglar["mir_x64_asm"]))[:400]
        sebep = "; ".join(log_hatalarini_bul(loglar["mir_x64_asm"]))[:300]
        return "MIR_X64_ASM_OR_TOOLCHAIN", sebep or f"status={kontroller.get('mir_x64_asm', {}).get('status')}"

    return "PASS_ALL_OBSERVED", ""


def csv_yaz(path: Path, satirlar: list[dict[str, Any]], alanlar: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        yazici = csv.DictWriter(f, fieldnames=alanlar, extrasaction="ignore")
        yazici.writeheader()
        yazici.writerows(satirlar)


def md_tablo(satirlar: list[dict[str, Any]], sutunlar: list[str], en_fazla_satir: int = 30) -> str:
    if not satirlar:
        return "_Kayıt yok._"

    satirlar_md = [
        "| " + " | ".join(sutunlar) + " |",
        "| " + " | ".join(["---"] * len(sutunlar)) + " |",
    ]
    for satir in satirlar[:en_fazla_satir]:
        degerler: list[str] = []
        for sutun in sutunlar:
            deger = str(satir.get(sutun, "")).replace("|", "/").replace("\n", " ")
            if len(deger) > 120:
                deger = deger[:117] + "..."
            degerler.append(deger)
        satirlar_md.append("| " + " | ".join(degerler) + " |")
    return "\n".join(satirlar_md)


def calisma_klasoru_mu(path: Path) -> bool:
    return (
        (path / "reports" / "differential_report.json").exists()
        or ((path / "logs").is_dir() and (path / "source").is_dir())
    )


def calisma_kokundeki_calisma_klasorleri(runs_dir: Path) -> list[Path]:
    if calisma_klasoru_mu(runs_dir):
        return [runs_dir]

    if not runs_dir.exists() or not runs_dir.is_dir():
        return []

    cocuklar = sorted([p for p in runs_dir.iterdir() if p.is_dir()])
    isaretli = [p for p in cocuklar if calisma_klasoru_mu(p)]
    if isaretli:
        return isaretli

    # Eski betiğe uyumluluk: rapor işaretleri yoksa alt klasörleri yine tarar.
    return cocuklar


def runs_klasoru_adaylari(kok: Path, max_derinlik: int = 6) -> list[tuple[Path, int]]:
    adaylar: list[tuple[Path, int]] = []
    kok = kok.resolve()
    for dirpath, dirnames, _filenames in os.walk(kok):
        path = Path(dirpath)
        try:
            derinlik = len(path.relative_to(kok).parts)
        except ValueError:
            derinlik = 0
        if derinlik >= max_derinlik:
            dirnames[:] = []

        if path.name.lower() == "runs":
            sayi = len([p for p in path.iterdir() if p.is_dir() and calisma_klasoru_mu(p)]) if path.is_dir() else 0
            if sayi > 0:
                adaylar.append((path, sayi))
                dirnames[:] = []

    adaylar.sort(key=lambda x: (-x[1], len(str(x[0]))))
    return adaylar


def varsayilan_runs_dir(max_derinlik: int) -> Path:
    cwd = Path.cwd().resolve()
    script_dir = Path(__file__).resolve().parent

    kisa_adaylar = [
        cwd / "runs",
        cwd / "_work" / "projects" / "default" / "runs",
        script_dir / "runs",
        script_dir.parent / "runs",
        script_dir / "_work" / "projects" / "default" / "runs",
    ]
    for aday in kisa_adaylar:
        if aday.exists() and aday.is_dir():
            return aday.resolve()

    for kok in [cwd, script_dir]:
        bulunan = runs_klasoru_adaylari(kok, max_derinlik=max_derinlik)
        if bulunan:
            return bulunan[0][0].resolve()

    return cwd


def argumanlari_oku(argv: list[str]) -> argparse.Namespace:
    epilog = r"""
Örnekler:
  python uxb_derin_analiz.py
  python uxb_derin_analiz.py -r runs
  python uxb_derin_analiz.py -r "C:\UXBc\uxb\_work\projects\default\runs"
  python uxb_derin_analiz.py -r runs -o reports\uxbrarp
  python uxb_derin_analiz.py --runs-ara

Notlar:
  - Eski uzun çıktı yolu kullanılmaz: reports/current/uxbrarp yerine reports/uxbrarp yazılır.
  - -r verilmezse program önce kısa 'runs' yollarını arar, sonra bulunduğu klasörde sınırlı arama yapar.
  - CSV dosyaları Excel için UTF-8 BOM ile yazılır.
"""
    parser = argparse.ArgumentParser(
        prog="uxb_derin_analiz.py",
        description="uXBasic test run klasörlerini okuyup Türkçe CSV ve Markdown analiz raporları üretir.",
        epilog=epilog,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        add_help=False,
    )
    parser._positionals.title = "Konumsal argümanlar"
    parser._optionals.title = "Seçenekler"
    parser.add_argument("-h", "--help", action="help", help="Bu yardım ekranını göster ve çık.")
    parser.add_argument("runs_yolu", nargs="?", help="İsteğe bağlı kısa runs klasörü yolu. Örnek: runs")
    parser.add_argument("-r", "--runs-dir", dest="runs_dir", help="Analiz edilecek runs klasörü.")
    parser.add_argument(
        "-o", "--out-dir", dest="out_dir", default="reports/uxbrarp",
        help="Raporların yazılacağı klasör. Varsayılan: reports/uxbrarp",
    )
    parser.add_argument(
        "--runs-ara", action="store_true",
        help="Geçerli klasör altında bulunabilen runs klasörlerini listele ve çık.",
    )
    parser.add_argument(
        "--max-derinlik", type=int, default=6,
        help="-r verilmezse runs araması için en fazla klasör derinliği. Varsayılan: 6",
    )
    parser.add_argument("--surum", action="version", version=f"%(prog)s {SURUM}", help="Program sürümünü göster ve çık.")
    return parser.parse_args(argv)


def calisma_satiri_uret(calisma: Path) -> dict[str, Any]:
    rapor_json = calisma / "reports" / "differential_report.json"
    kaynaklar = list((calisma / "source").glob("*")) if (calisma / "source").exists() else []
    kaynak = kaynaklar[0] if kaynaklar else None
    kaynak_adi = kaynak.name if kaynak else ""
    kaynak_metin = oku_metin(kaynak) if kaynak else ""
    ozellik_kodlari, komutlar = ozellikleri_bul(kaynak_metin, kaynak_adi)
    ozellik_adlari = [ozellik_tr(kod) for kod in ozellik_kodlari]

    if rapor_json.exists():
        veri, hata = oku_json(rapor_json)
        if hata or not veri:
            kontroller: dict[str, dict[str, Any]] = {}
            karsilastirma: dict[str, Any] = {}
            kirilan_kod, sebep = "JSON_READ_ERROR", hata
            durumlar = {katman: "ERROR" for katman in KATMAN_ADLARI}
            rc_degerleri = {katman: "" for katman in KATMAN_ADLARI}
        else:
            kontroller = {c.get("name"): c for c in veri.get("checks", []) if isinstance(c, dict)}
            karsilastirma = veri.get("comparison", {}) if isinstance(veri.get("comparison", {}), dict) else {}
            kirilan_kod, sebep = hatayi_sinifla(calisma, kontroller, karsilastirma)
            durumlar = {katman: kontroller.get(katman, {}).get("status", "MISSING") for katman in KATMAN_ADLARI}
            rc_degerleri = {katman: kontroller.get(katman, {}).get("returncode", "") for katman in KATMAN_ADLARI}
    else:
        karsilastirma = {}
        kirilan_kod = "RUNNER_REPORT_MISSING"
        sebep = "reports/differential_report.json yok. Bu klasör run çıktısı olmayabilir veya runner raporu üretmemiş olabilir."
        durumlar = {katman: "NO_REPORT" for katman in KATMAN_ADLARI}
        rc_degerleri = {katman: "" for katman in KATMAN_ADLARI}

    return {
        "calisma_id": calisma.name,
        "kaynak_dosya": kaynak_adi,
        "ozellikler": ";".join(ozellik_adlari),
        "ozellik_kodlari": ";".join(ozellik_kodlari),
        "komutlar": ";".join(komutlar),
        "ast_durumu": durum_tr(durumlar["ast_interpreter"]),
        "mir_durumu": durum_tr(durumlar["mir_interpreter"]),
        "x64_ast_durumu": durum_tr(durumlar["x64_ast_asm"]),
        "mir_x64_durumu": durum_tr(durumlar["mir_x64_asm"]),
        "ast_rc": rc_degerleri["ast_interpreter"],
        "mir_rc": rc_degerleri["mir_interpreter"],
        "x64_ast_rc": rc_degerleri["x64_ast_asm"],
        "mir_x64_rc": rc_degerleri["mir_x64_asm"],
        "ast_mir_esit": karsilastirma.get("ast_equals_mir", ""),
        "ast_ciktisi": str(karsilastirma.get("ast_output", "")).replace("\n", "\\n"),
        "mir_ciktisi": str(karsilastirma.get("mir_output", "")).replace("\n", "\\n"),
        "kirilan_katman": kirilma_tr(kirilan_kod),
        "kirilan_katman_kodu": kirilan_kod,
        "sebep": sebep,
    }


def ozetleri_uret(satirlar: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    test_gruplari: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for satir in satirlar:
        test_gruplari[satir["kaynak_dosya"]].append(satir)

    test_ozeti: list[dict[str, Any]] = []
    for kaynak, grup in sorted(test_gruplari.items()):
        test_ozeti.append({
            "kaynak_dosya": kaynak,
            "calisma_sayisi": len(grup),
            "ozellikler": grup[0]["ozellikler"],
            "ast_gecen": sum(r["ast_durumu"] == "GEÇTİ" for r in grup),
            "mir_gecen": sum(r["mir_durumu"] == "GEÇTİ" for r in grup),
            "x64_ast_gecen": sum(r["x64_ast_durumu"] == "GEÇTİ" for r in grup),
            "mir_x64_gecen": sum(r["mir_x64_durumu"] == "GEÇTİ" for r in grup),
            "ast_mir_esit_degil_sayisi": sum(str(r["ast_mir_esit"]) == "False" for r in grup),
            "kirilan_katmanlar": ";".join(f"{k}:{v}" for k, v in Counter(r["kirilan_katman"] for r in grup).most_common()),
            "ornek_sebep": next((r["sebep"] for r in grup if r["sebep"]), ""),
        })

    ozellik_gruplari: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for satir in satirlar:
        for ozellik_kodu in str(satir["ozellik_kodlari"]).split(";"):
            if ozellik_kodu:
                ozellik_gruplari[ozellik_kodu].append(satir)

    ozellik_ozeti: list[dict[str, Any]] = []
    for ozellik_kodu, grup in sorted(ozellik_gruplari.items()):
        toplam = len(grup)
        ozellik_ozeti.append({
            "ozellik_kodu": ozellik_kodu,
            "ozellik": ozellik_tr(ozellik_kodu),
            "calisma_sayisi": toplam,
            "benzersiz_test_sayisi": len(set(r["kaynak_dosya"] for r in grup)),
            "ast_gecis_orani": guvenli_oran(sum(r["ast_durumu"] == "GEÇTİ" for r in grup), toplam),
            "mir_gecis_orani": guvenli_oran(sum(r["mir_durumu"] == "GEÇTİ" for r in grup), toplam),
            "x64_ast_gecis_orani": guvenli_oran(sum(r["x64_ast_durumu"] == "GEÇTİ" for r in grup), toplam),
            "mir_x64_gecis_orani": guvenli_oran(sum(r["mir_x64_durumu"] == "GEÇTİ" for r in grup), toplam),
            "ast_mir_uyusmazlik_sayisi": sum(str(r["ast_mir_esit"]) == "False" for r in grup),
            "en_cok_kirilan_katmanlar": ";".join(f"{k}:{v}" for k, v in Counter(r["kirilan_katman"] for r in grup).most_common(5)),
            "ornek_testler": ";".join(sorted(set(r["kaynak_dosya"] for r in grup))[:10]),
        })

    katman_ozeti: list[dict[str, Any]] = []
    katman_gruplari: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for satir in satirlar:
        katman_gruplari[satir["kirilan_katman_kodu"]].append(satir)

    for kod, grup in katman_gruplari.items():
        katman_ozeti.append({
            "kirilan_katman": kirilma_tr(kod),
            "kirilan_katman_kodu": kod,
            "calisma_sayisi": len(grup),
            "benzersiz_test_sayisi": len(set(r["kaynak_dosya"] for r in grup)),
            "ornek_testler": ";".join(sorted(set(r["kaynak_dosya"] for r in grup))[:15]),
            "ornek_sebep": next((r["sebep"] for r in grup if r["sebep"]), ""),
        })
    katman_ozeti.sort(key=lambda x: x["calisma_sayisi"], reverse=True)

    durum_pivot: list[dict[str, Any]] = []
    durum_alanlari = [
        ("AST yorumlayıcı", "ast_durumu"),
        ("MIR yorumlayıcı", "mir_durumu"),
        ("x64 AST asm", "x64_ast_durumu"),
        ("MIR x64 asm", "mir_x64_durumu"),
    ]
    toplam_satir = len(satirlar)
    for katman_adi, alan in durum_alanlari:
        sayac = Counter(r[alan] for r in satirlar)
        for durum, sayi in sayac.items():
            durum_pivot.append({
                "katman": katman_adi,
                "durum": durum,
                "durum_kodu": durum,
                "sayi": sayi,
                "oran": guvenli_oran(sayi, toplam_satir),
            })

    uyusmazliklar = [r for r in satirlar if str(r["ast_mir_esit"]) == "False"]
    return test_ozeti, ozellik_ozeti, katman_ozeti, durum_pivot, uyusmazliklar


def rapor_yaz(outdir: Path, satirlar: list[dict[str, Any]], test_ozeti: list[dict[str, Any]], ozellik_ozeti: list[dict[str, Any]], katman_ozeti: list[dict[str, Any]], durum_pivot: list[dict[str, Any]], uyusmazliklar: list[dict[str, Any]], runs_dir: Path) -> None:
    rapor = [
        "# UXBc Çalışmaları Derin Analiz Raporu",
        f"- Sürüm: **{SURUM}**",
        f"- İncelenen runs klasörü: `{kisa_yol(runs_dir)}`",
        f"- Çalışma sayısı: **{len(satirlar)}**",
        f"- Benzersiz test sayısı: **{len(set(r['kaynak_dosya'] for r in satirlar)) if satirlar else 0}**",
        f"- AST-MIR çıktı uyuşmazlığı sayısı: **{len(uyusmazliklar)}**",
        "",
        "## Durum özeti",
        md_tablo(durum_pivot, DURUM_PIVOT_ALANLARI, 50),
        "",
        "## Kırılan katmanlar",
        md_tablo(katman_ozeti, KATMAN_OZET_ALANLARI, 50),
        "",
        "## Test özeti",
        md_tablo(test_ozeti, TEST_OZET_ALANLARI, 80),
        "",
        "## Özellik özeti",
        md_tablo(ozellik_ozeti, OZELLIK_OZET_ALANLARI, 80),
        "",
        "## AST-MIR çıktı uyuşmazlıkları",
        md_tablo(uyusmazliklar, ["kaynak_dosya", "calisma_id", "ozellikler", "ast_ciktisi", "mir_ciktisi", "sebep"], 80),
    ]
    (outdir / "UXBc_calismalari_derin_analiz_raporu.md").write_text("\n\n".join(rapor), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    args = argumanlari_oku(argv or sys.argv[1:])

    if args.runs_ara:
        adaylar = runs_klasoru_adaylari(Path.cwd(), max_derinlik=args.max_derinlik)
        if not adaylar:
            print("Runs klasörü bulunamadı.")
            return 1
        print("Bulunan runs klasörleri:")
        for yol, sayi in adaylar:
            print(f"  {kisa_yol(yol)}  ({sayi} çalışma klasörü)")
        return 0

    runs_girdi = args.runs_dir or args.runs_yolu
    runs_dir = Path(runs_girdi).expanduser().resolve() if runs_girdi else varsayilan_runs_dir(args.max_derinlik)
    outdir = Path(args.out_dir).expanduser()
    if not outdir.is_absolute():
        outdir = (Path.cwd() / outdir).resolve()

    if not runs_dir.exists():
        print(f"HATA: runs klasörü bulunamadı: {runs_dir}", file=sys.stderr)
        print("Çözüm: Programı proje kökünde çalıştırın veya -r ile runs yolunu verin. Örnek: python uxb_derin_analiz.py -r runs", file=sys.stderr)
        return 2

    calisma_klasorleri = calisma_kokundeki_calisma_klasorleri(runs_dir)
    outdir.mkdir(parents=True, exist_ok=True)

    satirlar = [calisma_satiri_uret(calisma) for calisma in calisma_klasorleri]
    test_ozeti, ozellik_ozeti, katman_ozeti, durum_pivot, uyusmazliklar = ozetleri_uret(satirlar)

    csv_yaz(outdir / "calisma_duzeyi_analizi.csv", satirlar, CALISMA_ALANLARI)
    csv_yaz(outdir / "test_ozeti.csv", test_ozeti, TEST_OZET_ALANLARI)
    csv_yaz(outdir / "ozellik_ozeti.csv", ozellik_ozeti, OZELLIK_OZET_ALANLARI)
    csv_yaz(outdir / "katman_hata_ozeti.csv", katman_ozeti, KATMAN_OZET_ALANLARI)
    csv_yaz(outdir / "durum_pivot.csv", durum_pivot, DURUM_PIVOT_ALANLARI)
    csv_yaz(outdir / "cikti_uyusmazlik_detaylari.csv", uyusmazliklar, CALISMA_ALANLARI)
    rapor_yaz(outdir, satirlar, test_ozeti, ozellik_ozeti, katman_ozeti, durum_pivot, uyusmazliklar, runs_dir)

    print("uXBasic derin analiz tamamlandı.")
    print(f"Runs klasörü : {kisa_yol(runs_dir)}")
    print(f"Çalışma sayısı: {len(satirlar)}")
    print(f"Rapor klasörü : {kisa_yol(outdir)}")
    print("Ana rapor     : " + kisa_yol(outdir / "UXBc_calismalari_derin_analiz_raporu.md"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
