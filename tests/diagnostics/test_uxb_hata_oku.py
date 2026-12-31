"""tools/diagnostics/uxb_hata_oku.py testleri. Koşum: python tests/diagnostics/test_uxb_hata_oku.py"""
import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("uxb_hata_oku", KOK / "tools/diagnostics/uxb_hata_oku.py")
oku = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oku)


def kos(*arg):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        kod = oku.main(list(arg))
    return kod, out.getvalue() + err.getvalue()


class HataOkuTesti(unittest.TestCase):
    def setUp(self):
        self.gecici = tempfile.TemporaryDirectory()
        self.addCleanup(self.gecici.cleanup)
        self.k = Path(self.gecici.name)

    def yaz(self, yol, veri):
        p = self.k / yol
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(veri if isinstance(veri, str) else json.dumps(veri), encoding="utf-8")
        return p

    def yuva(self, durum, tanilar=(), oturum="k1", **ek):
        kaynak = self.yaz("p.uxb", "CONST k = 1\na = (1 + 2\nk = 5\n")
        self.yaz("son/json/run_manifest.json", {"run_id": "k1", "status": durum, "source": str(kaynak), **ek})
        self.yaz("son/json/diagnostics/all_diagnostics.json", {"session_id": oturum, "diagnostics": list(tanilar)})
        return str(kaynak)

    def test_bilinen_konum_ve_isaret(self):
        kaynak = self.yuva("FAIL", [{"code": "PARSER_DIAGNOSTIC", "severity": "error", "layer": "parser",
                                     "message": "[PARSER_STMT_FAIL] [2:11] missing )",
                                     "source": {"file": str(self.k / "p.uxb"), "line": 2, "col": 11, "known": True}}])
        kod, m = kos("yuva", str(self.k))
        self.assertEqual(kod, 1)
        self.assertIn("HATA 1: PARSER_STMT_FAIL", m)
        self.assertIn(kaynak + ", 2. satır, 11. sütun", m)
        self.assertIn(">     2 | a = (1 + 2", m)

    def test_konum_iletiden(self):
        self.yuva("FAIL", [{"code": "UXB_AST_INTERPRETER_FAILED", "severity": "error", "layer": "ast_interpreter",
                            "message": "THROW deneme [line 3:1]", "source": {"file": "", "line": 0, "known": False}}])
        self.assertIn("3. satır, 1. sütun (dayanak: ileti)", kos("yuva", str(self.k))[1])

    def test_konumsuz_hatada_olasi_satir(self):
        self.yuva("FAIL", [{"code": "UXB_CONST_ASSIGNMENT", "severity": "error", "layer": "parser",
                            "message": "atama yapılamaz", "source": {"file": "", "line": 0, "known": False}}])
        self.yaz("son/logs/layer_events.log", "BEGIN|SOURCE_LOAD|p\nDIAG|PARSER|X|UXB_CONST_ASSIGNMENT: CONST eski\n"
                 "BEGIN|SOURCE_LOAD|p\nDIAG|PARSER|X|UXB_CONST_ASSIGNMENT: cannot assign to CONST k\n")
        self.assertIn("olası satır     3 | k = 5", kos("yuva", str(self.k))[1])

    def test_katalog_disi_kodlar_kaynakta_var(self):
        kat = oku.katalog_oku()
        kaynak = "".join(p.read_text(encoding="utf-8", errors="replace") for p in (KOK / "src").rglob("*.fbs"))
        self.assertEqual([k for k in oku.KATALOG_DISI if k not in kaynak], [])
        self.assertEqual([k for k in oku.KATALOG_DISI if k in kat], [])

    def test_baska_kosunun_tanisi_okunmaz(self):
        self.yuva("PASS", [{"code": "ESKI_HATA", "severity": "error", "message": "eski"}], oturum="k0")
        kod, m = kos("yuva", str(self.k))
        self.assertEqual(kod, 0)
        self.assertNotIn("ESKI_HATA", m)

    def test_yarim_kosu(self):
        self.yuva("RUNNING")
        self.yaz("son/logs/layer_events.log", "BEGIN|LEXER|p\nEND|LEXER|ok|\nBEGIN|PARSER|p\n")
        kod, m = kos("yuva", str(self.k))
        self.assertEqual(kod, 1)
        self.assertIn("açık kalan aşama: PARSER", m)

    def test_zarf_ve_dizi(self):
        self.assertEqual(oku.json_oku(self.yaz("a.json", {"payload": [1]})), [1])
        self.assertEqual(oku.json_oku(self.yaz("b.json", [2])), [2])

    def test_kod_komutu(self):
        self.assertEqual(kos("kod", "UXB_DIV_ZERO")[0], 0)
        self.assertIn("Önişlemci", kos("kod", "UXB_PREPROCESSOR_FAILED")[1])
        self.assertEqual(kos("kod", "OLMAYAN_KOD")[0], 2)
        self.assertIn("komut satırı", kos("kod", "20")[1])

    def test_her_katalog_sinifinin_onerisi_var(self):
        kat = oku.katalog_oku()
        self.assertGreater(len(kat), 300)
        self.assertEqual({v["sinif"] for v in kat.values()} - set(oku.SINIF), set())

    def test_yuva_yok_ve_bozuk_json(self):
        self.assertEqual(kos("yuva", str(self.k))[0], 2)
        self.yaz("son/json/run_manifest.json", "{bozuk")
        self.assertEqual(kos("yuva", str(self.k))[0], 2)

    def test_karsilastirma(self):
        def ozet(ad, durumlar, cases="c"):
            self.yaz(f"{ad}/paket/summary.json", {"cases_sha256": cases, "results": [
                {"case": t, "engine": "MIR", "passed": d, "steps": [{"exit": 0 if d else -999}]} for t, d in durumlar.items()]})
        ozet("eski", {"a": True, "b": False, "c": True})
        ozet("yeni", {"a": False, "b": True, "d": True}, "c2")
        kod, m = kos("karsilastir", str(self.k / "eski"), str(self.k / "yeni"))
        self.assertEqual(kod, 1)
        for beklenen in ("Gerileme: paket / a / MIR", "Düzelme: paket / b / MIR", "beklentiler değişmiş",
                         "Kapsam kaybı: 1", "Yeni kapsam : 1"):
            self.assertIn(beklenen, m)
        self.assertIn("zaman aşımı", kos("test", str(self.k / "yeni"))[1])


if __name__ == "__main__":
    unittest.main()
