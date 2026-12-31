#!/usr/bin/env python3
"""uXBasic hata okuyucu: derleme çıktısını ve test kanıtını okuyup hatayı Türkçe açıklar.

Kullanım (proje kökünden):
  python tools/diagnostics/uxb_hata_oku.py                       build altındaki en yeni koşuyu açıklar
  python tools/diagnostics/uxb_hata_oku.py yuva build/son        belirli bir koşuyu açıklar
  python tools/diagnostics/uxb_hata_oku.py derle prog.uxb        programı derler ve sonucu açıklar
  python tools/diagnostics/uxb_hata_oku.py kod UXB_DIV_ZERO      bir hata kodunu açıklar
  python tools/diagnostics/uxb_hata_oku.py ara "metin"           katalogda metin arar
  python tools/diagnostics/uxb_hata_oku.py liste [--markdown]    bütün kodları listeler
  python tools/diagnostics/uxb_hata_oku.py test <klasör>         düşen testleri sınıflandırır
  python tools/diagnostics/uxb_hata_oku.py karsilastir <eski> <yeni>   iki test koşusunu karşılaştırır

Çıkış kodu: 0 hata yok, 1 hata bulundu, 2 kullanım ya da okuma hatası.
Yalnız standart Python kitaplığını kullanır; hiçbir proje dosyasını değiştirmez.
Hata iletileri i18n/hata_katalogu.csv dosyasından okunur (tek kaynak).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
KATALOG = KOK / "i18n" / "hata_katalogu.csv"
KAYNAK_UZANTI = r"(?:uxb|bas|uxbh|uxh|bi)"

CIKIS = {
    0: "başarı", 1: "ayrıştırma ya da anlam hatası",
    2: "yapılandırma, kaynak dosya, önişlemci ya da sözcükleyici hatası",
    3: "dış kod birlikte çalışma hatası", 4: "dış kod birlikte çalışma hatası",
    5: "AST yorumlayıcı hatası", 6: "x64 assembly üretimi hatası", 7: "NASM ya da rapor yazma hatası",
    8: "ara rapor üretimi hatası", 9: "ara rapor üretimi hatası", 10: "ara rapor üretimi hatası",
    11: "MIR kurma hatası", 12: "MIR iyileştirme hatası", 13: "MIR yorumlayıcı hatası",
    14: "x64 derleme ya da AST raporu hatası", 15: "koşu raporu yazılamadı", 16: "MIR raporu yazılamadı",
    17: "AST sözleşme hatası", 18: "MIR doğrulama hatası", 19: "x64 üretim politikası hatası",
    20: "bilinmeyen ya da geçersiz komut satırı seçeneği", 21: "genişletilmiş kayan nokta kitaplığı eksik",
    22: "çıktı ya da günlük yazılamadı", 23: "web arka ucu hatası", 24: "hizmet denetimi hatası",
    25: "iki yorumlayıcının sonuçları farklı", 26: "x64 karşılaştırma hatası", 27: "kapanış denetimi hatası",
    28: "tanı ya da kaynak eşleme denetimi hatası", 30: "kaldırılmış ya da desteklenmeyen seçenek",
}
# Katalog sınıfı -> (aşama, öneri, bakılacak dosya)
SINIF = {
    "CLI": ("Komut satırı", "Komutu ve seçenek adlarını denetleyin; `uxb hlp <fiil>` geçerli seçenekleri gösterir.", "terminal iletisi"),
    "Path": ("Dosya yolu", "Dosyanın varlığını, yolun yazımını ve erişim iznini denetleyin.", "json/run_manifest.json"),
    "Include": ("Dosya içerme", "INCLUDE satırındaki göreli yolu ve dosya uzantısını denetleyin.", "json/frontend/preprocess/preprocessed.uxb"),
    "Preprocessor": ("Önişlemci", "%% ile başlayan yönergenin yazımını ve blok sonunu denetleyin.", "json/frontend/preprocess/preprocessed.uxb"),
    "Lexer": ("Sözcükleyici", "Kapanmamış tırnak, hatalı sayı ya da tanınmayan karakter arayın.", "json/frontend/lexer/lexer_diagnostics.json"),
    "Parser": ("Ayrıştırıcı", "Gösterilen satırda eksik ayraç, sözcük ya da blok sonu arayın.", "logs/parse_errors.txt"),
    "AST": ("Söz dizimi ağacı", "Kullanılan yapının bu hedefte desteklenip desteklenmediğini denetleyin.", "json/frontend/parser/ast.json"),
    "Semantic": ("Anlam denetimi", "Adın tanımını, görünürlüğünü ve kullanım kuralını denetleyin.", "json/semantic/symbols.json"),
    "Type": ("Tür denetimi", "Değişkenin bildirilen türünü ve verilen değerin türünü karşılaştırın.", "json/semantic/symbols.json"),
    "Layout": ("Bellek yerleşimi", "Kayıt türünün alanlarını denetleyin.", "json/semantic/layouts.json"),
    "LibraryType": ("Kütüphane türü", "Kütüphane türünün seçilen hedefte desteklenip desteklenmediğini denetleyin.", "json/runtime/runtime_route_matrix.json"),
    "MIR": ("MIR", "Hatayı veren yapıyı küçük bir programa indirip yeniden deneyin.", "json/mir/mir_verify_semantic.json"),
    "Interpreter": ("Yorumlayıcı", "İletide belirtilen satırdaki işlemi ve değişken değerlerini denetleyin.", "json/execution/"),
    "Runtime": ("Çalışma zamanı", "Program derlenmiş, çalışırken durmuştur; sıfıra bölme, dizi sınırı, dosya ve değer aralığı denetlenir.", "json/execution/"),
    "Task": ("Görev ve kilit", "Görevlerin birbirini beklemesini ve kilitlerin bırakılmasını denetleyin.", "json/execution/"),
    "BIG": ("Büyük sayı", "Büyük sayı kitaplığının ve kullanılan türün desteğini denetleyin.", "json/execution/"),
    "Backend": ("Arka uç", "Yapının seçilen hedefte desteklenip desteklenmediğini denetleyin.", "json/backend/backend_matrix.json"),
    "X64": ("x64 üretimi", "Assembly ve bağlama iletilerini okuyun.", "exe/x64_build/build_all.stderr.txt"),
    "JS": ("JavaScript üretimi", "Kullanılan özelliğin JavaScript hedefindeki desteğini denetleyin.", "json/backend/js/report.json"),
    "WAT": ("WebAssembly üretimi", "Kullanılan özelliğin WebAssembly hedefindeki desteğini denetleyin.", "json/backend/wasm/report.json"),
    "WASM": ("WebAssembly üretimi", "Kullanılan özelliğin WebAssembly hedefindeki desteğini denetleyin.", "json/backend/wasm/report.json"),
    "Browser": ("Tarayıcı", "Özelliğin tarayıcı ortamı gerektirip gerektirmediğini denetleyin.", "web/browser/"),
    "FFI": ("Dış işlev çağrısı", "DLL adını, işlev adını ve bağımsız değişken türlerini denetleyin.", "json/build/active_bind_plan.json"),
    "Report": ("Rapor yazma", "Çıktı klasörünün yazılabilir olduğunu ve diskte yer bulunduğunu denetleyin.", "logs/"),
    "I18N": ("İleti dili", "Dil seçeneği olarak tr ya da en kullanın.", "terminal iletisi"),
    "Test": ("Test denetimi", "Test koşucusunun günlüğünü inceleyin.", "summary.json"),
    "Internal": ("Derleyici içi", "Hata programda olmayabilir; en küçük örnekle birlikte bildirin.", "logs/"),
    "General": ("Genel", "İletinin seviyesini denetleyin; bilgi kaydı olabilir.", "logs/"),
}
# Kaynakta kullanılan, katalogda ayrı satırı olmayan kodlar (yalnız bu aracın açıklaması; ileti yine esastır).
KATALOG_DISI = {
    "PARSER_DIAGNOSTIC": "Ayrıştırıcının genel tanı kodu; özel kod iletinin içindedir",
    "PARSER_STMT_FAIL": "Deyim çözümlenemedi; eksik ya da yanlış yerde bir öge var",
    "LEXER_DIAGNOSTIC": "Sözcükleyicinin genel tanı kodu",
    "LEX_UNTERMINATED_STRING": "Metin değişmezinin kapanış tırnağı yok",
    "LEX_INVALID_NUMBER": "Taban önekinden sonra rakam yok",
    "LEX_UNKNOWN_CHAR": "Dilde tanımlı olmayan karakter",
    "LEX_PREPROCESS_FAILED": "Sözcükleyiciye gelen metin önişlemciden hatayla çıktı",
    "CLI_MISSING_OPTION_VALUE": "Değer isteyen seçeneğe değer verilmedi",
    "CLI_WASM_OUT_REQUIRED": "--emit-wasm seçeneği --wasm-out ile çıktı dosyası ister",
    "CLI_PROGRAM_OUTPUT_REQUIRES_RUN": "Program çıktısı raporu, programı çalıştıran bir komut ister",
    "CLI_ROUTE_OPTION_MISMATCH": "Seçenek, seçilen komutun izlediği yolda kullanılamaz",
    "PREPROCESSOR_UNKNOWN_COMMAND": "Bilinmeyen önişlemci komutu",
    "PREPROCESSOR_INCLUDE_MISSING_PATH": "%%INCLUDE yönergesinde dosya yolu yok",
    "PREPROCESSOR_LOCK_META_MISSING_KEY": "Kilitlenecek meta değerin adı yok",
    "PREPROCESSOR_EVAL_SYNTAX": "%%EVAL yazımı hatalı; biçim: %%EVAL AD = DEĞER",
    "PREPROCESSOR_EVAL_EXPRESSION_INVALID": "%%EVAL ifadesi tamsayı aritmetiği olmalı",
    "PREPROCESSOR_LOOP_NESTING_LIMIT": "Önişlemci döngüleri izin verilenden derin iç içe",
    "PREPROCESSOR_FOR_ITERATION_LIMIT": "Önişlemci FOR döngüsü yineleme sınırını aştı",
    "PREPROCESSOR_REPEAT_ITERATION_LIMIT": "Önişlemci REPEAT döngüsü yineleme sınırını aştı",
    "PREPROCESSOR_REPEAT_COUNT_NEGATIVE": "Önişlemci REPEAT sayısı negatif",
    "PREPROCESSOR_REPEAT_NOT_CLOSED": "Önişlemci REPEAT bloğu kapatılmadı",
    "PREPROCESSOR_CONFIG_FILE_NOT_FOUND": "Önişlemci yapılandırma dosyası bulunamadı",
    "PREPROCESSOR_POST_SYNTAX": "%%POST yazımı hatalı; biçim: %%POST komut [değerler]",
    "PREPROCESSOR_TEMPLATE_PARAM_SYNTAX": "%%TEMPLATE_PARAM yazımı hatalı; biçim: ad anahtar = değer",
    "PREPROCESSOR_TEMPLATE_APPLY_SYNTAX": "%%TEMPLATE_APPLY yazımı hatalı; biçim: ad TO \"dosya\"",
    "PREPROCESSOR_PATCH_DIRECTIVE_OUTSIDE_BLOCK": "Yama yönergesi yama bloğunun dışında",
    "PREPROCESSOR_PATCH_FILE_SYNTAX": "Yama bloğunda dosya yönergesinin yazımı hatalı",
    "PREPROCESSOR_PATCH_REPLACE_SYNTAX": "Yama bloğunda değiştirme yönergesinin yazımı hatalı",
    "PREPROCESSOR_PATCH_TEXT_SYNTAX": "Yama bloğunda metin yönergesinin yazımı hatalı",
    "PREPROCESSOR_PATCH_UNKNOWN_LINE": "Yama bloğunda tanınmayan satır",
    "PREPROCESSOR_PATCH_UNKNOWN_DIRECTIVE": "Yama bloğunda bilinmeyen yönerge",
    "PREPROCESSOR_PATCH_TARGET_UNSAFE": "Yamanın hedef yolu izin verilen alanın dışında",
    "PREPROCESSOR_PATCH_TARGET_MISSING": "Yamanın hedef dosyası yok",
    "PREPROCESSOR_PATCH_TARGET_LIMIT": "Yama bloğunda hedef sayısı sınırı aşıldı",
    "PREPROCESSOR_BRIDGE_NESTED": "Köprü bloğu başka bir köprü bloğunun içinde",
    "PREPROCESSOR_BRIDGE_FIELD_WITHOUT_BEGIN": "Köprü alanı %%BRIDGE_BEGIN dışında",
    "PREPROCESSOR_BRIDGE_FIELD_EMPTY": "Köprü alanının değeri boş",
    "PREPROCESSOR_BRIDGE_PORT_INVALID": "Köprü bağlantı noktası geçersiz",
    "PREPROCESSOR_BRIDGE_INCOMPLETE": "Köprü bloğunda HOST, PORT, TRANSPORT ya da PROTOCOL eksik",
    "PREPROCESSOR_BRIDGE_END_WITHOUT_BEGIN": "%%BRIDGE_END için başlangıç yok",
    "PREPROCESSOR_BRIDGE_WITHOUT_END": "Köprü bloğu kapatılmadı",
    "WAT_IMPORT_BINDING_MISSING": "WebAssembly içe aktarma bağlaması eksik",
    "UXB_TUPLE_TYPE_MISSING": "Ayraçlı dizi (a, b) hedef türü bilinmeden kullanıldı",
}
KATMAN_SINIF = {
    "preprocessor": "Preprocessor", "lexer": "Lexer", "parser": "Parser", "semantic": "Semantic",
    "ast_interpreter": "Interpreter", "mir_interpreter": "Interpreter", "mir_build": "MIR", "x64_build": "X64",
    "cli": "CLI", "source_load": "Path", "runtime": "Runtime", "x64_ast_codegen": "X64", "mir_x64_codegen": "X64",
}
ONEK_SINIF = (("PREPROCESSOR_", "Preprocessor"), ("PREPROCESS_", "Preprocessor"), ("LEX_INCLUDE", "Include"),
              ("LEX", "Lexer"), ("PARSER_", "Parser"), ("CLI_", "CLI"), ("FFI_", "FFI"), ("RUNTIME_", "Runtime"),
              ("MIR_", "MIR"), ("X64_", "X64"))
KOD = re.compile(r"\b(?:E\.\d{4}|[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+)\b")


class OkumaHatasi(Exception):
    pass


# ---------------------------------------------------------------- katalog
def katalog_oku(yol: Path = KATALOG) -> dict:
    kayit = {}
    if not yol.is_file():
        return kayit
    for satir in yol.read_text(encoding="utf-8-sig").splitlines():
        alan = [x.strip() for x in satir.split(";")]
        if len(alan) == 4 and not satir.startswith("#") and alan[0] != "kod":
            kayit[alan[0]] = {"sinif": alan[1], "en": alan[2], "tr": alan[3]}
    return kayit


def kod_sinifi(kod: str, kat: dict, katman: str = "") -> str:
    if kod in kat:
        return kat[kod]["sinif"]
    m = re.fullmatch(r"UXB_(\w+)_FAILED", kod)
    if m and m[1].lower() in KATMAN_SINIF:
        return KATMAN_SINIF[m[1].lower()]
    for onek, sinif in ONEK_SINIF:
        if kod.startswith(onek):
            return sinif
    return KATMAN_SINIF.get(katman.lower(), "General")


def kod_acikla(kod: str, kat: dict) -> str:
    if kod in kat:
        return kat[kod]["tr"]
    if kod in KATALOG_DISI:
        return KATALOG_DISI[kod]
    m = re.fullmatch(r"UXB_(\w+)_FAILED", kod)
    if m:
        return f"{m[1]} aşaması başarısız (genel aşama kodu)"
    return "katalogda ayrı açıklaması yok; iletiyi esas alın"


# ---------------------------------------------------------------- dosya okuma
def metin_oku(yol: Path) -> str:
    try:
        return yol.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return ""


def json_oku(yol: Path):
    """Zarflı, düz nesne ve düz dizi biçimlerini aynı içeriğe indirger; dosya yoksa None."""
    if not yol.is_file():
        return None
    try:
        veri = json.loads(metin_oku(yol))
    except json.JSONDecodeError as hata:
        raise OkumaHatasi(f"JSON çözümlenemedi: {yol} ({hata})") from hata
    return veri["payload"] if isinstance(veri, dict) and "payload" in veri else veri


def yol_duzelt(yol: str) -> str:
    return re.sub(r"\\{2,}", r"\\", yol or "")


def yuva_bul(verilen: Path) -> Path:
    yol = verilen.resolve()
    if yol.is_file():
        yol = yol.parent
    for aday in (yol, *yol.parents):
        if (aday / "json" / "run_manifest.json").is_file():
            return aday
    adaylar = [p.parent.parent for p in yol.glob("*/json/run_manifest.json")]
    if not adaylar:
        raise OkumaHatasi(f"derleme çıktısı bulunamadı: {verilen} (json/run_manifest.json yok)")
    return max(adaylar, key=lambda y: (y / "json" / "run_manifest.json").stat().st_mtime)


# ---------------------------------------------------------------- konum
def konum_bul(tani: dict) -> tuple:
    """(dosya, satır, sütun, dayanak) döndürür; bilinmeyen değer 0'dır."""
    kaynak = tani.get("source") if isinstance(tani.get("source"), dict) else {}
    dosya = yol_duzelt(kaynak.get("file", ""))
    if kaynak.get("known") and kaynak.get("line", 0) > 0:
        return dosya, kaynak["line"], kaynak.get("col", 0), "tanı kaydı"
    ileti = " ".join(tani.get(a) or "" for a in ("message", "message_tr", "message_en"))
    m = re.search(r"\[line (\d+):(\d+)\]", ileti) or re.search(r"\[(\d+):(\d+)\]", ileti) or re.search(r"@(\d+):(\d+)", ileti)
    if m and int(m[1]) > 0:
        return dosya, int(m[1]), int(m[2]), "ileti"
    m = re.search(r"\[?((?:[A-Za-z]:)?[^\[\]:\"]+\." + KAYNAK_UZANTI + r"):(\d+)", ileti)
    if m:
        return yol_duzelt(m[1].strip()), int(m[2]), 0, "ileti"
    return dosya, 0, 0, ""


def kaynak_goster(dosya: str, satir: int, sutun: int, cevre: int = 1) -> list:
    satirlar = metin_oku(Path(dosya)).splitlines() if dosya else []
    if not (0 < satir <= len(satirlar)):
        return []
    cikti = []
    for n in range(max(1, satir - cevre), min(len(satirlar), satir + cevre) + 1):
        metin = satirlar[n - 1].replace("\t", " ")
        cikti.append(f"  {'>' if n == satir else ' '} {n:>5} | {metin}")
        if n == satir and sutun > 0:
            cikti.append("          | " + " " * (sutun - 1) + "^")
    return cikti


def olasi_satirlar(dosya: str, ileti: str, en_cok: int = 5) -> list:
    """Konum yoksa iletide geçen adın kaynaktaki satırlarını bulur."""
    adlar = re.findall(r"\bCONST (\w+)", ileti) or re.findall(r"['\"]([A-Za-z_]\w*)['\"]", ileti)
    if not adlar or not dosya:
        return []
    kalip = re.compile(r"\b" + re.escape(adlar[0]) + r"\b", re.I)
    return [(n, s.strip()) for n, s in enumerate(metin_oku(Path(dosya)).splitlines(), 1) if kalip.search(s)][:en_cok]


# ---------------------------------------------------------------- yuva çözümleme
def yuva_coz(yuva: Path, kat: dict) -> dict:
    kunye = json_oku(yuva / "json/run_manifest.json") or {}
    sonuc = {"yuva": str(yuva), "kosu": kunye.get("run_id", ""), "durum": str(kunye.get("status", "")).upper(),
             "kaynak": yol_duzelt(kunye.get("source", "")), "surum": kunye.get("tool_version", ""),
             "hatalar": [], "uyarilar": [], "notlar": []}
    tani_belgesi = json_oku(yuva / "json/diagnostics/all_diagnostics.json") or {}
    if tani_belgesi.get("session_id") and sonuc["kosu"] and tani_belgesi["session_id"] != sonuc["kosu"]:
        sonuc["notlar"].append("Tanı belgesi başka bir koşuya ait; hatalar bu belgeden okunmadı.")
        tani_belgesi = {}
    for tani in tani_belgesi.get("diagnostics", []):
        if tani.get("severity") == "info":
            continue
        ileti = tani.get("message_tr") or tani.get("message", "")
        # Ayrıntı (ör. adın kendisi) bazen yalnız aşama günlüğündeki ham iletide bulunur.
        ingilizce = gunluk_ayrintisi(yuva, tani.get("code", "")) or tani.get("message_en", "")
        dosya, satir, sutun, dayanak = konum_bul(tani)
        ana = tani.get("code", "")
        # İletinin içindeki kod çoğu kez ana koddan daha özeldir.
        ic = [k for k in KOD.findall(ileti) if k != ana and (k in kat or f"[{k}]" in ileti or f"{k}:" in ileti)]
        ozel = ic[0] if ic else ana
        sinif = kod_sinifi(ozel, kat, tani.get("layer", ""))
        if sinif == "General":
            sinif = kod_sinifi(ana, kat, tani.get("layer", ""))
        asama, oneri, bak = SINIF[sinif]
        dosya = dosya or sonuc["kaynak"]
        kayit = {"kod": ana, "ozel_kod": ozel, "aciklama": kod_acikla(ozel, kat), "asama": asama, "ileti": ileti,
                 "ayrinti": "" if ingilizce in ("", ileti) or ingilizce in ileti else ingilizce, "dosya": dosya, "satir": satir, "sutun": sutun, "konum_dayanagi": dayanak, "oneri": oneri, "bak": bak,
                 "olasi_satirlar": [] if satir else olasi_satirlar(dosya, f"{ingilizce} {ileti}")}
        sonuc["uyarilar" if tani.get("severity") == "warning" else "hatalar"].append(kayit)
    if tani_belgesi.get("error_limit_reached"):
        sonuc["notlar"].append(f"Hata sınırına ({tani_belgesi.get('error_limit')}) ulaşıldı; listede olmayan hatalar bulunabilir.")
    if sonuc["durum"] == "RUNNING":
        sonuc["notlar"].append(yarim_kosu(yuva))
    if sonuc["durum"] == "FAIL" and not sonuc["hatalar"]:
        sonuc["hatalar"].append(kunyeden_hata(kunye, sonuc["kaynak"], kat))
    if sonuc["durum"] == "PASS":
        uretim_denetle(yuva, kunye, sonuc)
    return sonuc


def gunluk_ayrintisi(yuva: Path, kod: str) -> str:
    """layer_events.log birikir; yalnız son koşunun DIAG satırlarında kodu arar."""
    son_kosu = metin_oku(yuva / "logs/layer_events.log").rpartition("BEGIN|SOURCE_LOAD|")[2]
    for satir in son_kosu.splitlines():
        alan = satir.split("|", 3)
        if alan[0] == "DIAG" and len(alan) == 4 and kod and kod in alan[3]:
            return alan[3]
    return ""


def kunyeden_hata(kunye: dict, kaynak: str, kat: dict) -> dict:
    ileti = kunye.get("message", "") or "künyede ayrıntı yok"
    kodlar = KOD.findall(ileti)
    kod = kodlar[0] if kodlar else ""
    asama, oneri, bak = SINIF[kod_sinifi(kod, kat, kunye.get("phase", ""))]
    dosya, satir, sutun, dayanak = konum_bul({"message": ileti, "source": {"file": kaynak}})
    return {"kod": kod, "ozel_kod": kod, "aciklama": kod_acikla(kod, kat) if kod else "", "asama": asama, "ileti": ileti,
            "ayrinti": "", "dosya": dosya, "satir": satir, "sutun": sutun, "konum_dayanagi": dayanak, "oneri": oneri, "bak": bak,
            "olasi_satirlar": []}


def yarim_kosu(yuva: Path) -> str:
    acik = []
    for satir in metin_oku(yuva / "logs/layer_events.log").splitlines():
        alan = satir.split("|")
        if alan[0] == "BEGIN" and len(alan) > 1:
            acik.append(alan[1])
        elif alan[0] == "END" and len(alan) > 1 and alan[1] in acik:
            acik.remove(alan[1])
    if acik:
        return f"Koşu bitiş kaydı yazmamış; açık kalan aşama: {acik[-1]}. Derleyici sürüyor ya da beklenmedik biçimde kapanmış."
    return "Koşu bitiş kaydı yazmamış; açık kalan aşama saptanamadı."


def uretim_denetle(yuva: Path, kunye: dict, sonuc: dict) -> None:
    """Künye başarılıyken üretilmiş olması gereken dosyaların gerçekten bulunduğunu denetler."""
    if (kunye.get("execution") or {}).get("x64_build"):
        belge = yuva / "json/backend/x64/exe_artifact_manifest.json"
        exe = yol_duzelt((json_oku(belge) or {}).get("exe_path", ""))
        if exe and Path(exe).is_file():
            sonuc["notlar"].append(f"Üretilen program: {Path(exe)}")
        elif exe:
            sonuc["notlar"].append(f"Program yolu yazılmış ama dosya yok: {exe}")
    for ad in ("ast_exec_result.json", "mir_exec_result.json"):
        belge = yuva / "json/execution" / ad
        # Eski bir koşudan kalan sonuç dosyası yanıltmasın: künyeden belirgin biçimde eskiyse okunmaz.
        if belge.is_file() and belge.stat().st_mtime >= (yuva / "json/run_manifest.json").stat().st_mtime - 120:
            icerik = json_oku(belge) or {}
            if icerik.get("status") == "FAIL":
                sonuc["notlar"].append(f"Yorumlayıcı hatası ({ad}): {icerik.get('error_text', '')}")


def yuva_yaz(s: dict) -> None:
    print("=" * 72)
    print(f"Koşu     : {s['kosu']}\nSonuç    : {s['durum']}\nKaynak   : {s['kaynak']}\nKlasör   : {s['yuva']}")
    print("=" * 72)
    for baslik, liste in (("HATA", s["hatalar"]), ("UYARI", s["uyarilar"])):
        for no, h in enumerate(liste, 1):
            print(f"\n{baslik} {no}: {h['ozel_kod']}")
            print(f"  Açıklama : {h['aciklama']}")
            if h["ozel_kod"] != h["kod"]:
                print(f"  Genel kod: {h['kod']}")
            print(f"  Aşama    : {h['asama']}")
            print(f"  İleti    : {h['ileti']}")
            if h["ayrinti"]:
                print(f"  Ayrıntı  : {h['ayrinti']}")
            if h["satir"]:
                yer = f"{h['satir']}. satır" + (f", {h['sutun']}. sütun" if h["sutun"] else "")
                print(f"  Konum    : {h['dosya']}, {yer} (dayanak: {h['konum_dayanagi']})")
                for satir in kaynak_goster(h["dosya"], h["satir"], h["sutun"]):
                    print("  " + satir)
            else:
                print("  Konum    : kaydedilmemiş")
                for n, metin in h["olasi_satirlar"]:
                    print(f"     olası satır {n:>5} | {metin}")
            print(f"  Öneri    : {h['oneri']}")
            print(f"  Bakılacak: {h['bak']}")
    for n in s["notlar"]:
        print(f"\nNOT: {n}")
    if not s["hatalar"]:
        print("\nDerleme hatası kaydedilmemiş." if s["durum"] == "PASS" else "\nTanı kaydı bulunamadı.")
    elif len(s["hatalar"]) > 1:
        print("\nDüzeltmeye 1. hatadan başlayın; sonrakiler onun sonucu olabilir.")


# ---------------------------------------------------------------- derle
def derleyici_bul(verilen: str) -> Path:
    for aday in (verilen, os.environ.get("UXB_EXE", ""), str(KOK / "bin" / "uxb.exe"), shutil.which("uxb") or ""):
        if aday and Path(aday).is_file():
            return Path(aday).resolve()
    raise OkumaHatasi("uxb.exe bulunamadı; --uxb ile yolunu verin")


def derle(a, kat: dict) -> int:
    uxb, program = derleyici_bul(a.uxb), Path(a.program)
    if not program.is_file():
        raise OkumaHatasi(f"program bulunamadı: {program}")
    cikti = Path(a.cikti).resolve() if a.cikti else Path(tempfile.mkdtemp(prefix="uxb_hata_oku_"))
    komut = [str(uxb), *a.fiil.split(), str(program.resolve()), "--out-root", str(cikti), *a.ek]
    try:
        try:
            p = subprocess.run(komut, capture_output=True, timeout=a.sure)
        except subprocess.TimeoutExpired:
            print(f"ZAMAN AŞIMI: komut {a.sure} saniyede bitmedi. Sonsuz döngü ya da girdi bekleme olabilir.")
            return 1
        ozet = {"komut": komut, "cikis": p.returncode, "anlam": CIKIS.get(p.returncode, "tanımsız çıkış kodu")}
        ciktisi = p.stdout.decode("utf-8", "replace").strip()
        hata_kanali = p.stderr.decode("utf-8", "replace").strip()
        try:
            sonuc = yuva_coz(yuva_bul(cikti), kat)
        except OkumaHatasi:
            sonuc = None  # Komut satırı hatasında çıktı klasörü hiç açılmaz.
        if a.json:
            print(json.dumps({**ozet, "stdout": ciktisi, "stderr": hata_kanali, "sonuc": sonuc}, ensure_ascii=False, indent=2))
        else:
            print(f"Çıkış kodu: {p.returncode} ({ozet['anlam']})")
            if ciktisi:
                print("--- standart çıktı ---\n" + ciktisi)
            if sonuc:
                yuva_yaz(sonuc)
            elif hata_kanali:
                print("--- derleyici iletisi ---\n" + hata_kanali)
        return 0 if p.returncode == 0 else 1
    finally:
        if not a.cikti:
            shutil.rmtree(cikti, ignore_errors=True)  # Yalnız bu çağrının açtığı geçici klasör.


# ---------------------------------------------------------------- kod, ara, liste
def kod_yaz(kod: str, kat: dict) -> int:
    kod = kod.strip().upper()
    if re.fullmatch(r"\d{1,2}", kod):
        n = int(kod)
        print(f"Derleyici çıkış kodu {n}: {CIKIS.get(n, 'tanımsız')}")
        return 0 if n in CIKIS else 2
    asama, oneri, bak = SINIF[kod_sinifi(kod, kat)]
    print(f"{kod}\n  Açıklama : {kod_acikla(kod, kat)}")
    if kod in kat:
        print(f"  İngilizce: {kat[kod]['en']}")
    print(f"  Aşama    : {asama}\n  Öneri    : {oneri}\n  Bakılacak: {bak}")
    return 0 if kod in kat or kod in KATALOG_DISI or re.fullmatch(r"UXB_\w+_FAILED", kod) else 2


def ara(metin: str, kat: dict) -> int:
    m = metin.casefold()
    bulunan = [(k, v) for k, v in kat.items() if m in k.casefold() or m in v["tr"].casefold() or m in v["en"].casefold()]
    for k, v in bulunan:
        print(f"{k}  [{v['sinif']}]  {v['tr']}")
    print(f"{len(bulunan)} kod bulundu")
    return 0 if bulunan else 2


def liste(markdown: bool, kat: dict) -> int:
    if not markdown:
        for k, v in kat.items():
            print(f"{k}\t{v['sinif']}\t{v['tr']}")
        return 0
    for sinif in dict.fromkeys(v["sinif"] for v in kat.values()):
        satirlar = [(k, v["tr"]) for k, v in kat.items() if v["sinif"] == sinif]
        print(f"\n**{sinif}** ({len(satirlar)})\n\n| Kod | Açıklama |\n|---|---|")
        for k, tr in satirlar:
            print(f"| `{k}` | {tr.replace('|', chr(92) + '|')} |")
    return 0


# ---------------------------------------------------------------- test kanıtları
def test_oku(yol: Path) -> tuple:
    """Klasördeki sonuçları {(paket, test, motor): kayıt} olarak ve beklenti özetlerini döndürür."""
    ozetler = [yol] if yol.is_file() else sorted(yol.rglob("summary.json"))
    kayitlar, beklenti = {}, {}
    for o in ozetler:
        veri = json_oku(o)
        if isinstance(veri, dict) and isinstance(veri.get("results"), list):
            paket = o.parent.name
            beklenti[paket] = veri.get("cases_sha256", "")
            for r in veri["results"]:
                if isinstance(r, dict) and "case" in r and "engine" in r:
                    kayitlar[(paket, r["case"], r["engine"])] = r
    if not kayitlar:
        raise OkumaHatasi(f"test sonucu bulunamadı: {yol} (summary.json yok ya da biçimi farklı)")
    return kayitlar, beklenti


def dusus_sinifi(r: dict) -> str:
    adimlar = r.get("steps") or [{}]
    son = adimlar[-1].get("exit")
    if son == -999:
        return "zaman aşımı"
    if son == -998:
        return "çalıştırılacak dosya üretilmedi"
    if any(not d.get("matched") for d in (r.get("file_checks") or {}).values()):
        return "beklenen dosya farklı ya da yok"
    if len(adimlar) == 1:
        return "derleme ya da yorumlama sonucu beklenenden farklı"
    return "program çalışırken hata verdi" if son else "çıktı beklenenden farklı"


def test_yaz(yol: Path) -> int:
    kayitlar, _ = test_oku(yol)
    dusen = {k: r for k, r in kayitlar.items() if not r.get("passed")}
    print(f"Toplam {len(kayitlar)}, geçen {len(kayitlar) - len(dusen)}, düşen {len(dusen)}")
    for (paket, test, motor), r in sorted(dusen.items()):
        gozlenen = " | ".join(str(r.get("actual", "")).split("\n"))[:200]
        print(f"\n{paket} / {test} / {motor}\n  Sınıf   : {dusus_sinifi(r)}\n  Gözlenen: {gozlenen}")
    return 1 if dusen else 0


def karsilastir(eski_yol: Path, yeni_yol: Path) -> int:
    (eski, eb), (yeni, yb) = test_oku(eski_yol), test_oku(yeni_yol)
    for paket in sorted(set(eb) & set(yb)):
        if eb[paket] != yb[paket]:
            print(f"UYARI: {paket} paketinde beklentiler değişmiş; fark yalnız derleyiciye bağlanamaz.")
    grup = {}
    for k in sorted(set(eski) | set(yeni)):
        e, y = eski.get(k), yeni.get(k)
        if e is None or y is None:
            ad = "Yeni kapsam" if e is None else "Kapsam kaybı"
        else:
            ad = {(False, True): "Düzelme", (True, False): "Gerileme", (True, True): "Süreklilik",
                  (False, False): "Süren hata"}[(bool(e.get("passed")), bool(y.get("passed")))]
        grup.setdefault(ad, []).append(k)
    for ad in ("Gerileme", "Düzelme", "Süren hata", "Süreklilik", "Yeni kapsam", "Kapsam kaybı"):
        print(f"{ad:<12}: {len(grup.get(ad, []))}")
    for ad in ("Gerileme", "Düzelme", "Süren hata"):
        for k in grup.get(ad, []):
            print(f"  {ad}: {' / '.join(k)}")
    return 1 if grup.get("Gerileme") else 0


# ---------------------------------------------------------------- giriş
def main(argv=None) -> int:
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            akis.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="uXBasic hatalarını okur ve Türkçe açıklar.")
    alt = ap.add_subparsers(dest="is_")
    p = alt.add_parser("yuva", help="bir derleme çıktısını açıklar")
    p.add_argument("klasor", nargs="?", default="build")
    p.add_argument("--json", action="store_true", help="sonucu JSON olarak yazar")
    p = alt.add_parser("derle", help="programı derler ya da çalıştırır, sonucu açıklar")
    p.add_argument("program")
    p.add_argument("--fiil", default="run", help='uxb fiili: run, bld, mir, jsw, wat (varsayılan: run)')
    p.add_argument("--uxb", default="", help="uxb.exe yolu")
    p.add_argument("--cikti", default="", help="çıktı kökü; verilmezse geçici klasör kullanılır ve silinir")
    p.add_argument("--sure", type=int, default=120, help="zaman sınırı (saniye)")
    p.add_argument("--json", action="store_true")
    p.add_argument("--ek", action="append", default=[], help="derleyiciye ek seçenek; yinelenebilir (--ek=--strict)")
    p = alt.add_parser("kod", help="hata kodunu ya da çıkış kodunu açıklar")
    p.add_argument("kod")
    p = alt.add_parser("ara", help="katalogda metin arar")
    p.add_argument("metin")
    p = alt.add_parser("liste", help="bütün kodları listeler")
    p.add_argument("--markdown", action="store_true")
    p = alt.add_parser("test", help="düşen testleri sınıflandırır")
    p.add_argument("klasor")
    p = alt.add_parser("karsilastir", help="iki test koşusunu karşılaştırır")
    p.add_argument("eski")
    p.add_argument("yeni")
    a = ap.parse_args(argv if argv is not None else (sys.argv[1:] or ["yuva"]))
    if not a.is_:
        ap.error("bir iş adı verin")
    kat = katalog_oku()
    try:
        if a.is_ == "yuva":
            s = yuva_coz(yuva_bul(Path(a.klasor)), kat)
            print(json.dumps(s, ensure_ascii=False, indent=2)) if a.json else yuva_yaz(s)
            return 1 if s["hatalar"] or s["durum"] in ("FAIL", "RUNNING") else 0
        if a.is_ == "derle":
            return derle(a, kat)
        if a.is_ == "test":
            return test_yaz(Path(a.klasor))
        if a.is_ == "karsilastir":
            return karsilastir(Path(a.eski), Path(a.yeni))
        if not kat:
            raise OkumaHatasi(f"hata kataloğu bulunamadı: {KATALOG}")
        return kod_yaz(a.kod, kat) if a.is_ == "kod" else ara(a.metin, kat) if a.is_ == "ara" else liste(a.markdown, kat)
    except OkumaHatasi as hata:
        print(f"HATA: {hata}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
