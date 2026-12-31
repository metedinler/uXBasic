"""uXBasic anahtar sözcük kapsam testleri üreticisi (2026-12-17, Claude).

Amaç: tests/ ve xtestx/ altında 20'den az test dosyasında geçen anahtar sözcükler için
olumlu ve olumsuz test programları üretmek. Beklenen değerler derleyicinin çıktısından
ALINMAZ: Python'da bağımsız hesaplanır (64 bit tümleyen aritmetiği, math, ctypes)
ya da tasarım belgelerindeki tanımdan yazılır. Böylece derleyici hatası beklentiye kopyalanmaz.

Biçim tests/kv_kapanis ile aynıdır (aynı koşucu -Kok ile koşar):
  ak_<sozcuk>_<nn>.uxb                program
  expected/ak_<...>.txt               birebir beklenen çıktı
  expected/ak_<...>.contains.txt      ALL=<metin>: çıktı bu metni içermeli (olumsuz testler)
expected/ak_<...>.engines.txt       her test için motor sözleşmesi (ürün ya da native altküme)

Kullanım:
  python tests/anahtar_kapsam/uret_anahtar_testleri.py            # klasörü yeniden üretir
  python tests/anahtar_kapsam/uret_anahtar_testleri.py --liste    # sözcük başına test sayısı
Koşma:
  pwsh -NoProfile -File tests/kv_kapanis/run_kv_kapanis_tests.ps1 -Uxb bin/uxb.exe -Kok tests/anahtar_kapsam -Paralel 6
"""
import ctypes, math, os, sys

KOK = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(KOK, 'expected')
# R2/S-803: ürün motorları MIR, native x64, JS ve WASM'dır; AST ve eski
# AST-x64 dondurulmuştur. Native-only yüzeylerin motor filtresi aşağıda
# otomatik olarak MIR/x64'e daraltılır (S-822/S-346/S-686).
URUN = 'MIR x64 JS WASM'
NATIVE_ONLY = {'SADD', 'VARPTR', 'CODEPTR', 'LPTR', 'CODEVAR'}
TESTLER = []                      # (sozcuk, ad, kaynak, beklenen | None, contains | None, motorlar | None, aciklama)


def ekle(soz, kaynak, beklenen=None, contains=None, motorlar=None, aciklama=''):
    if soz.upper() in NATIVE_ONLY:
        motorlar = 'MIR x64'
    n = sum(1 for t in TESTLER if t[0] == soz) + 1
    ad = 'ak_%s_%02d' % (soz.lower(), n)
    TESTLER.append((soz, ad, kaynak.strip('\n'), beklenen, contains, motorlar, aciklama))


def ii(x):  # 32 bit işaretli tümleyen
    x &= 0xFFFFFFFF
    return x - (1 << 32) if x & 0x80000000 else x


def f(v):   # uXBasic sabiti olarak kayan nokta (bilimsel gösterim yok)
    s = repr(float(v))
    if 'e' in s or 'E' in s:
        s = ('%.20f' % v).rstrip('0')
    return s


CIFTLER = [(0, 0), (0, 1), (1, 0), (1, 1), (6, 3), (12, 10), (-1, 0), (0, -1), (-1, -1), (255, 15),
           (5, 9), (100, 37), (-7, 3), (7, -3), (1024, 1023), (-256, 255), (2, 2), (13, 13), (40, 2), (-5, -9)]

# ---------------------------------------------------------------- 1. mantık işleçleri (bit düzeyi)
ISLEC = {
    'NAND': lambda a, b: ~(a & b), 'NOR': lambda a, b: ~(a | b), 'XNOR': lambda a, b: ~(a ^ b),
    'EQV': lambda a, b: ~(a ^ b),
    'IMP': lambda a, b: (~a) | b,
}
for soz, fn in ISLEC.items():
    for i, (a, b) in enumerate(CIFTLER[:13]):
        if i % 2 == 0:
            src = 'PRINT %d %s %d' % (a, soz, b) if a >= 0 and b >= 0 else 'PRINT (%d) %s (%d)' % (a, soz, b)
        else:
            src = 'DIM a AS I32 = %d\nDIM b AS I32 = %d\nPRINT a %s b' % (a, b, soz)
        ekle(soz, src, str(ii(fn(a, b))), aciklama='bit düzeyi %s; beklenen Python ile 32 bit tümleyen' % soz)
    # bileşik kullanım: öncelik (50/40/45 düzeyleri) yerine parantezli açık ifade
    ekle(soz, 'DIM s AS I32 = 0\nFOR i AS I32 = 0 TO 3\n    s = s + ((i %s 1) & 1)\nNEXT\nPRINT s' % soz,
         str(sum(fn(i, 1) & 1 for i in range(4))), aciklama='döngü içinde %s' % soz)

# ---------------------------------------------------------------- 2. kısa devre ANDALSO / ORELSE
YAN = 'FUNCTION Yan(v AS I32) AS I32\n    PRINT "yan"; v\n    RETURN v\nEND FUNCTION\n'
for soz in ('ANDALSO', 'ORELSE'):
    for a in (0, 1, 2, -1, 5):
        for b in (0, 1):
            if soz == 'ANDALSO':
                cagri = a != 0; sonuc = a != 0 and b != 0
            else:
                cagri = a == 0; sonuc = a != 0 or b != 0
            src = YAN + 'DIM a AS I32 = %d\nIF a %s Yan(%d) THEN\n    PRINT "evet"\nELSE\n    PRINT "hayir"\nEND IF' % (a, soz, b)
            satir = []
            if cagri: satir.append('yan%d' % b)
            satir.append('evet' if sonuc else 'hayir')
            ekle(soz, src, '\n'.join(satir), aciklama='%s ikinci işleneni yalnız gerekince hesaplar' % soz)
    ekle(soz, 'PRINT CINT(1 %s 0)' % soz, '0' if soz == 'ANDALSO' else '-1')

# ---------------------------------------------------------------- 3. kaydırma / döndürme (U32)
for k, v in enumerate([1, 2, 255, 4096, 0x80000000, 0xFFFFFFFF, 12345, 7]):
    s = (k % 5) + 1
    ekle('SHR', 'DIM a AS U32 = %d\nPRINT a SHR %d' % (v, s), str((v & 0xFFFFFFFF) >> s), aciklama='U32 mantıksal sağa kaydırma')
    r = ((v >> s) | (v << (32 - s))) & 0xFFFFFFFF
    ekle('ROR', 'DIM a AS U32 = %d\nPRINT a ROR %d' % (v, s), str(r), aciklama='U32 sağa döndürme (genişlik = tip, S-219)')

# ---------------------------------------------------------------- 4. trigonometri, karekök
TRIG = {'SIN': math.sin, 'COS': math.cos, 'TAN': math.tan, 'ATN': math.atan}
DEGER = [0.0, 0.5, 1.0, 1.5, 2.0, 0.25, 3.0, 0.75, 1.25, 2.5, 0.1, 0.9, 4.0, 9.0, 16.0, 100.0, 0.01, 2.25]
HEDEF_SAYI = {'SIN': 5, 'COS': 6, 'TAN': 7, 'ATN': 9}
# SQRT kaldırıldı (TIP-P6): kanonik ad SQR. Eski ad açık iletiyle reddedilir; SQR aynı değerleri verir.
for x in DEGER[:8]:
    ekle('SQRT', 'DIM x AS F64 = %s\nPRINT SQRT(x)' % f(x), contains='SQRT kaldirildi', aciklama='olumsuz: SQRT kaldırıldı, SQR kullanılır (TIP-P6)')
    ekle('SQRT', 'DIM x AS F64 = %s\nPRINT ABS(SQR(x) - (%s)) < 0.000000001' % (f(x), f(math.sqrt(x))), '-1',
         aciklama='SQRT yerine SQR(%s) = %s (Python math)' % (x, math.sqrt(x)))
for soz, fn in TRIG.items():
    for x in DEGER[:HEDEF_SAYI[soz]]:
        y = fn(x)
        ekle(soz, 'DIM x AS F64 = %s\nPRINT ABS(%s(x) - (%s)) < 0.000000001' % (f(x), soz, f(y)), '-1',
             aciklama='%s(%s) = %s (Python math)' % (soz, x, y))
    ekle(soz, 'PRINT %s("a")' % soz, contains='ERROR', aciklama='olumsuz: metin argüman derleme hatası (S-739 NUMONLY)')

# ---------------------------------------------------------------- 5. özel kayan nokta değerleri
OZEL = [('ISNAN', 'ISNAN(NAN)', '-1'), ('ISNAN', 'ISNAN(1.5)', '0'), ('ISNAN', 'ISNAN(INF - INF)', '-1'),
        ('ISINF', 'ISINF(INF)', '-1'), ('ISINF', 'ISINF(-INF)', '-1'), ('ISINF', 'ISINF(0.0)', '0'),
        ('ISINF', 'ISINF(INF * 2)', '-1'), ('ISINF', 'ISINF(NAN)', '0'), ('ISINF', 'ISINF(1E308 * 10)', '-1'),
        ('ISINF', 'ISINF(-1.0 / 0.0)', '-1'),
        ('ISFINITE', 'ISFINITE(2.5)', '-1'), ('ISFINITE', 'ISFINITE(INF)', '0'), ('ISFINITE', 'ISFINITE(NAN)', '0'),
        ('ISFINITE', 'ISFINITE(-INF)', '0'), ('ISFINITE', 'ISFINITE(0.0)', '-1'), ('ISFINITE', 'ISFINITE(-1E300)', '-1'),
        ('ISFINITE', 'ISFINITE(1E308 * 10)', '0'), ('ISFINITE', 'ISFINITE(1.0 / 3.0)', '-1')]
for soz, ifade, bek in OZEL:
    ekle(soz, 'DIM x AS F64 = 0\nPRINT %s' % ifade, bek, aciklama='IEEE 754 özel değer')
for ifade, bek in [('INF > 1E308', '-1'), ('-INF < -1E308', '-1'), ('INF = INF', '-1'), ('ISINF(INF)', '-1'),
                   ('ISNAN(0.0 * INF)', '-1'), ('INF + 1 = INF', '-1'), ('-INF = INF', '0'), ('ISINF(INF / 2)', '-1'),
                   ('ISFINITE(INF)', '0'), ('INF > 0', '-1'), ('ISNAN(INF)', '0'), ('ISINF(-INF * -1)', '-1')]:
    ekle('INF', 'PRINT %s' % ifade, bek, aciklama='INF sabiti')
for ifade, bek in [('NAN = NAN', '0'), ('NAN <> NAN', '-1'), ('ISNAN(NAN + 1)', '-1'), ('ISNAN(NAN * 0)', '-1'),
                   ('NAN > 0', '0'), ('NAN < 0', '0'), ('ISFINITE(NAN)', '0'), ('ISNAN(-NAN)', '-1')]:
    ekle('NAN', 'PRINT %s' % ifade, bek, aciklama='NAN sabiti: IEEE karşılaştırmaları yanlıştır')

# ---------------------------------------------------------------- 6. F128, ONE/ZERO, DEC
for a, b in [(1.5, 2.5), (0.25, 0.75), (10, 32), (3, 3), (100.5, 0.5), (-2, 6), (7.25, 0.75), (1, 1), (2.5, 1.5), (64, 64)]:
    ekle('F128', 'DIM x AS F128 = %s\nDIM y AS F128 = %s\nPRINT x + y = %s' % (f(a), f(b), f(a + b)), '-1', aciklama='F128 toplama')
for i in range(17):
    v = i % 3
    if i < 6:
        ekle('ONE', 'PRINT CINT(ONE) + %d' % v, str(-1 + v), aciklama='ONE = TRUE eş adı: CINT(ONE) = -1 (tests/operators_codex2/aliases)')
    elif i < 12:
        ekle('ONE', 'DIM x AS I32 = ONE\nPRINT x * %d' % (v + 2), str(-(v + 2)))
    else:
        ekle('ONE', 'IF ONE THEN\n    PRINT "dogru"\nELSE\n    PRINT "yanlis"\nEND IF', 'dogru')
for i in range(15):
    if i < 5:
        ekle('ZERO', 'PRINT CINT(ZERO) + %d' % i, str(i))
    elif i < 10:
        ekle('ZERO', 'DIM x AS I32 = ZERO\nPRINT x + %d' % i, str(i))
    else:
        ekle('ZERO', 'IF ZERO THEN\n    PRINT "dogru"\nELSE\n    PRINT "yanlis"\nEND IF', 'yanlis')
for tip, v in [('I32', 10), ('I64', 0), ('I32', -5), ('I8', 1), ('U8', 1), ('I16', 300), ('I64', 1000000), ('U32', 7)]:
    ekle('DEC', 'DIM a AS %s = %d\nDEC a\nPRINT a' % (tip, v), str(v - 1), aciklama='DEC birer azaltır')
for v, n in [(10, 3), (5, 5), (0, 2), (100, 1)]:
    ekle('DEC', 'DIM a AS I32 = %d\nFOR i AS I32 = 1 TO %d\n    DEC a\nNEXT\nPRINT a' % (v, n), str(v - n))

# ---------------------------------------------------------------- 7. metin
for s, bek in [('ab  ', 'ab'), ('  ab  ', '  ab'), ('', ''), ('x', 'x'), ('a b ', 'a b'), ('    ', ''),
               ('çğü  ', 'çğü'), ('1 2 3   ', '1 2 3'), ('tab\t', 'tab\t')]:
    ekle('RTRIM', 'PRINT "[" + RTRIM("%s") + "]"' % s, '[%s]' % bek, aciklama='RTRIM yalnız sağdaki boşlukları siler')
for n in (0, 1, 3, 10):
    ekle('SPACE', 'PRINT "[" + SPACE(%d) + "]"\nPRINT LEN(SPACE(%d))' % (n, n), '[%s]\n%d' % (' ' * n, n))
for s in ('abc', 'x', 'uzun metin'):
    ekle('SADD', 'DIM s AS STRING = "%s"\nPRINT SADD(s) <> 0' % s, '-1', aciklama='SADD metin verisinin adresi')
for s, n in [('abc', 3), ('çğü', 3), ('', 0), ('İstanbul', 8), ('a', 1)]:
    ekle('CPLEN', 'PRINT CPLEN("%s")\nPRINT LEN("%s")' % (s, s), '%d\n%d' % (n, len(s.encode('utf-8'))),
         aciklama='CPLEN karakter (kod noktası), LEN bayt sayısı (S-807)')

# ---------------------------------------------------------------- 8. program ortamı
ARGC_SRC = ['PRINT ARGC()', 'DIM n AS I32 = ARGC()\nPRINT n', 'PRINT ARGC() + 1', 'IF ARGC() = 0 THEN\n    PRINT "argumansiz"\nEND IF',
            'PRINT ARGC() >= 0', 'DIM s AS I32 = 0\nFOR i AS I32 = 1 TO ARGC()\n    s = s + 1\nNEXT\nPRINT s',
            'FUNCTION Say() AS I32\n    RETURN ARGC()\nEND FUNCTION\nPRINT Say()', 'PRINT STR(ARGC())', 'PRINT IFF(ARGC() > 0, "var", "yok")',
            'DIM a(3) AS I32\na(ARGC()) = 5\nPRINT a(0)', 'PRINT ARGC() * 10', 'SELECT CASE ARGC()\nCASE 0\n    PRINT "sifir"\nCASE ELSE\n    PRINT "baska"\nEND SELECT',
            'PRINT ARGC() = ARGC()', 'DIM k AS I64 = ARGC()\nPRINT k', 'PRINT -ARGC()']
ARGC_BEK = ['0', '0', '1', 'argumansiz', '-1', '0', '0', '0', 'yok', '5', '0', 'sifir', '-1', '0', '0']
for s, b in zip(ARGC_SRC, ARGC_BEK):
    ekle('ARGC', s, b, aciklama='argümansız çalıştırmada ARGC() = 0 (S-779)')
ekle('ARGC', 'PRINT ARGC', contains='UXB_CALL_PAREN_REQUIRED', aciklama='olumsuz: yerleşik parantezsiz (S-783)')
for s, b in [('PRINT ENVIRON("UXB_OLMAYAN_DEGISKEN_XYZ") = ""', '-1'), ('PRINT LEN(ENVIRON("PATH")) > 0', '-1'),
             ('DIM p AS STRING = ENVIRON("PATH")\nPRINT LEN(p) > 0', '-1'), ('PRINT LEN(ENVIRON("UXB_YOK_123"))', '0'),
             ('IF ENVIRON("PATH") <> "" THEN\n    PRINT "var"\nEND IF', 'var'), ('PRINT "[" + ENVIRON("UXB_YOK_456") + "]"', '[]'),
             ('FUNCTION Ortam(ad AS STRING) AS STRING\n    RETURN ENVIRON(ad)\nEND FUNCTION\nPRINT Ortam("UXB_YOK_789") = ""', '-1'),
             ('DIM ad AS STRING = "PATH"\nPRINT LEN(ENVIRON(ad)) > 0', '-1'), ('PRINT ENVIRON("") = ""', '-1'),
             ('PRINT LEN(ENVIRON("SYSTEMROOT")) > 0', '-1'), ('PRINT INSTR(UCASE(ENVIRON("SYSTEMROOT")), "WINDOWS") > 0', '-1'),
             ('PRINT ENVIRON("UXB_YOK_A") = ENVIRON("UXB_YOK_B")', '-1'), ('DIM n AS I32 = LEN(ENVIRON("PATH"))\nPRINT n > 5', '-1')]:
    ekle('ENVIRON', s, b, motorlar='MIR x64', aciklama='ENVIRON: tanımsız ad boş metin')
ekle('ENVIRON', 'PRINT ENVIRON()', contains='ERROR', aciklama='olumsuz: argümansız')
ekle('ENVIRON', 'PRINT ENVIRON(5)', contains='ERROR', aciklama='olumsuz: sayı argüman')
for s, b in [('PRINT LEN(ARGV(0)) > 0', '-1'), ('DIM p AS STRING = ARGV(0)\nPRINT LEN(p) > 0', '-1'),
             ('PRINT ARGV(1) = ""', '-1'), ('PRINT LEN(ARGV(5))', '0'), ('IF ARGC() = 0 THEN\n    PRINT ARGV(1) = ""\nEND IF', '-1'),
             ('DIM i AS I32 = 1\nPRINT "[" + ARGV(i) + "]"', '[]'), ('FUNCTION A1() AS STRING\n    RETURN ARGV(1)\nEND FUNCTION\nPRINT A1() = ""', '-1'),
             ('PRINT LEN(ARGV(2)) = 0', '-1'), ('DIM s AS STRING = ARGV(3)\nPRINT LEN(s)', '0'), ('PRINT ARGV(0) <> ""', '-1'),
             ('PRINT ARGV(1) = ARGV(2)', '-1'), ('PRINT LEN(ARGV(1) + "x")', '1')]:
    ekle('ARGV', s, b, aciklama='ARGV(0) program adı, yoksa boş metin')
for s in ('PRINT ARGV()', 'PRINT ARGV("a")', 'PRINT ARGV(1, 2)'):
    ekle('ARGV', s, contains='ERROR', aciklama='olumsuz kullanım')

# ---------------------------------------------------------------- 9. bellek (VIRTUAL sandbox adresleri)
GEN = {'B': (1, 0xFF), 'W': (2, 0xFFFF), 'D': (4, 0xFFFFFFFF), 'Q': (8, 0xFFFFFFFFFFFFFFFF)}
for w, (n, m) in GEN.items():
    for k, v in enumerate([1, 65, 200, 12345, 305419896, 7]):
        v &= m
        ekle('POKE' + w, 'DIM x AS I64 = %d\nPOKE%s x, %d\nPRINT PEEK%s(x)' % (4096 + 64 * k, w, v, w), str(v),
             aciklama='POKE%s/PEEK%s gidiş-dönüş (%d bayt, işaretsiz)' % (w, w, n))
for k, v in enumerate([5, 300, 70000, 2 ** 40, 1, 99]):
    ekle('PEEKQ', 'DIM x AS I64 = %d\nPOKEQ x, %d\nPRINT PEEKQ(x) = %d' % (8192 + 64 * k, v, v), '-1')
    ekle('PEEKW', 'DIM x AS I64 = %d\nPOKEW x, %d\nPRINT PEEKW(x)' % (8192 + 64 * k, v & 0xFFFF), str(v & 0xFFFF))
for k, v in enumerate([1, 2, 3, 77, 128, 255, 0, 42, 9, 10, 11]):
    ekle('POKE', 'DIM x AS I64 = %d\nPOKE x, %d\nPRINT PEEK(x)' % (12288 + 16 * k, v), str(v), aciklama='POKE/PEEK bayt')
    ekle('PEEK', 'DIM x AS I64 = %d\nPOKEB x, %d\nPRINT PEEK(x) = PEEKB(x)' % (12288 + 16 * k, v), '-1')
for w, (n, m) in GEN.items():
    for k, (v, adet) in enumerate([(7, 4), (1, 1), (200, 3), (0, 2), (99, 5)]):
        v &= m
        top = v * adet
        src = ('DIM x AS I64 = %d\nMEMFILL%s x, %d, %d\nDIM s AS I64 = 0\nFOR i AS I32 = 0 TO %d\n    s = s + PEEK%s(x + i * %d)\nNEXT\nPRINT s'
               % (16384 + 256 * k, w, v, adet, adet - 1, w, n))
        ekle('MEMFILL' + w, src, str(top), aciklama='MEMFILL%s hedef, değer, adet (belge §2)' % w)
        src = ('DIM x AS I64 = %d\nDIM y AS I64 = %d\nFOR i AS I32 = 0 TO %d\n    POKE%s x + i * %d, %d + i\nNEXT\nMEMCOPY%s y, x, %d\n'
               'DIM s AS I64 = 0\nFOR i AS I32 = 0 TO %d\n    s = s + PEEK%s(y + i * %d)\nNEXT\nPRINT s'
               % (20480 + 512 * k, 20480 + 512 * k + 256, adet - 1, w, n, v, w, adet, adet - 1, w, n))
        ekle('MEMCOPY' + w, src, str(sum(v + i for i in range(adet))), aciklama='MEMCOPY%s hedef, kaynak, adet (belge §2: hedef önce)' % w)
for s in ('HI', 'abc', 'uXBasic', 'x'):
    src = 'DIM x AS I64 = 24576\nPOKES x, "%s"\nDIM t AS STRING = ""\nFOR i AS I32 = 0 TO %d\n    t = t + CHR(PEEKB(x + i))\nNEXT\nPRINT t' % (s, len(s) - 1)
    ekle('POKES', src, s, aciklama='POKES metin baytlarını yazar')
    ekle('PEEKS', 'DIM x AS I64 = 24576\nPOKES x, "%s"\nPRINT PEEKS(x, %d)' % (s, len(s)), s, aciklama='PEEKS(adres, uzunluk) metin okur')

# ---------------------------------------------------------------- 10. döngüler, DATA/RESTORE, IFF
for n in range(1, 16):
    ekle('UNTIL', 'DIM i AS I32 = 0\nDIM s AS I32 = 0\nDO\n    i = i + 1\n    s = s + i\nLOOP UNTIL i >= %d\nPRINT s' % n, str(n * (n + 1) // 2),
         aciklama='DO … LOOP UNTIL gövdeyi en az bir kez çalıştırır')
for n in range(0, 8):
    ekle('WEND', 'DIM i AS I32 = 0\nDIM s AS I32 = 0\nWHILE i < %d\n    i = i + 1\n    s = s + i * i\nWEND\nPRINT s' % n, str(sum(j * j for j in range(1, n + 1))))
VERI = [[10, 20, 30], [1, 2], [5], [7, 8, 9, 10], [100, 200], [3, 1, 4, 1, 5], [9, 9], [11, 12, 13], [-1, -2], [0, 0, 1], [42], [6, 7]]
for v in VERI:
    src = ('DIM a AS I32\nDIM s AS I32 = 0\nDATA %s\nFOR i AS I32 = 1 TO %d\n    READ a\n    s = s + a\nNEXT\nRESTORE\nREAD a\nPRINT s; " "; a'
           % (', '.join(map(str, v)), len(v)))
    ekle('RESTORE', src, '%d %d' % (sum(v), v[0]), aciklama='etiketsiz RESTORE başa sarar (S-804)')
ekle('RESTORE', 'DIM a AS I32\nDATA 1\nREAD a\nREAD a\nPRINT a', contains='exhausted', aciklama='olumsuz: veri tükendi (derleme anında yakalanır)')
for k, (kos, a, b) in enumerate([('1 > 0', '"evet"', '"hayir"'), ('0', '10', '20'), ('2 = 3', '1', '2')]):
    bek = {0: 'evet', 1: '20', 2: '2'}[k]
    ekle('IFF', 'PRINT IFF(%s, %s, %s)' % (kos, a, b), bek, aciklama='IFF(koşul, a, b) seçim işlevi')
ekle('IFF', 'PRINT 1 IFF 1', contains='XNOR', aciklama='olumsuz (S-809): IFF işleç değildir, XNOR kullanılır')

# ---------------------------------------------------------------- 11. kaldırılmış adlar (olumsuz)
for soz in ('NXOR', 'EQA'):
    for a, b in [(1, 1), (0, 1), (5, 3)]:
        ekle(soz, 'PRINT %d %s %d' % (a, soz, b), contains='XNOR', aciklama='olumsuz (S-809): eski eş ad, XNOR kullanılır')
for s in ('PRINT VALINT("42")', 'DIM x AS I32 = VALINT("7")\nPRINT x', 'PRINT VALINT("abc")'):
    ekle('VALINT', s, contains='VALINT kaldirildi', aciklama='olumsuz (R2 0156/D-050): VALINT yok, VALI32 kullanılır')
for s in ('DIM x AS BIGINT', 'DIM x AS BIGI\nx = BIGINIT(BIGINT, "5")\nPRINT x'):
    ekle('BIGINT', s, contains='BIGI', aciklama='olumsuz (S-808): BIGINT kaldırıldı, BIGI kullanılır')

# ---------------------------------------------------------------- 12. yapı düzeni (ctypes ile bağımsız hesap)
class V2(ctypes.Structure): _fields_ = [('x', ctypes.c_float), ('y', ctypes.c_float)]
class P1(ctypes.Structure): _pack_ = 1; _fields_ = [('tag', ctypes.c_uint8), ('value', ctypes.c_uint32)]
class K3(ctypes.Structure): _fields_ = [('a', ctypes.c_uint8), ('b', ctypes.c_double), ('c', ctypes.c_int16)]
class K4(ctypes.Structure): _fields_ = [('a', ctypes.c_int32), ('b', ctypes.c_uint8), ('c', ctypes.c_int64)]
class U1(ctypes.Union): _fields_ = [('a', ctypes.c_uint64), ('b', ctypes.c_double)]
class U2(ctypes.Union): _fields_ = [('a', ctypes.c_int32), ('b', ctypes.c_uint8)]
class U3(ctypes.Union): _fields_ = [('a', ctypes.c_uint8), ('b', ctypes.c_int16), ('c', ctypes.c_int64)]
YAPI = {
    'V2': ('STRUCT', '', [('x', 'F32'), ('y', 'F32')], V2), 'P1': ('STRUCT', ' PACK 1', [('tag', 'U8'), ('value', 'U32')], P1),
    'K3': ('STRUCT', '', [('a', 'U8'), ('b', 'F64'), ('c', 'I16')], K3), 'K4': ('STRUCT', '', [('a', 'I32'), ('b', 'U8'), ('c', 'I64')], K4),
    'U1': ('UNION', '', [('a', 'U64'), ('b', 'F64')], U1), 'U2': ('UNION', '', [('a', 'I32'), ('b', 'U8')], U2),
    'U3': ('UNION', '', [('a', 'U8'), ('b', 'I16'), ('c', 'I64')], U3),
}
def yapi_src(ad):
    tur, ek, alan, _ = YAPI[ad]
    return '%s %s ABI C%s\n%s\nEND %s\n' % (tur, ad, ek, '\n'.join('    %s AS %s' % a for a in alan), tur)
for ad, (tur, ek, alan, ct) in YAPI.items():
    soz = tur
    ekle(soz, yapi_src(ad) + 'PRINT SIZEOF(%s)' % ad, str(ctypes.sizeof(ct)), aciklama='C ABI boyutu (ctypes)')
    for a, _ in alan:
        ekle(soz, yapi_src(ad) + 'PRINT OFFSETOF(%s, "%s")' % (ad, a), str(getattr(ct, a).offset), aciklama='C ABI alan ofseti (ctypes)')
for v in (258, 1, 65535, 65536, 513):
    ekle('UNION', 'UNION UB\n    a AS I32\n    b AS U8\nEND UNION\nDIM u AS UB\nu.a = %d\nPRINT u.b' % v, str(v & 0xFF), aciklama='ortak bellek: düşük bayt (little endian)')
ekle('PACK', yapi_src('P1') + 'PRINT SIZEOF(P1)', '5')
for ad in ('K3', 'K4', 'V2'):
    tur, _, alan, ct = YAPI[ad]
    src = 'STRUCT %sP ABI C PACK 1\n%s\nEND STRUCT\nPRINT SIZEOF(%sP)' % (ad, '\n'.join('    %s AS %s' % a for a in alan), ad)
    ekle('PACK', src, str(sum({'U8': 1, 'I16': 2, 'I32': 4, 'F32': 4, 'F64': 8, 'I64': 8, 'U32': 4}[t] for _, t in alan)), aciklama='PACK 1 dolgu yok')
for al in (8, 16, 32):
    ekle('ALIGN', 'STRUCT A%d ABI C ALIGN %d\n    v AS F64\nEND STRUCT\nPRINT SIZEOF(A%d)' % (al, al, al), str(max(8, al)), aciklama='ALIGN n boyutu n katına yuvarlar')
    ekle('ALIGN', 'STRUCT B%d ABI C ALIGN %d\n    a AS U8\n    b AS I32\nEND STRUCT\nPRINT SIZEOF(B%d)' % (al, al, al), str(max(8, al)))
ekle('ALIGN', 'STRUCT AX ABI C ALIGN 3\n    v AS I32\nEND STRUCT\nPRINT 1', contains='ERROR', aciklama='olumsuz: hizalama 2nin kuvveti olmalı')

# ---------------------------------------------------------------- 13. nesne yönelimli değiştiriciler (tasarım anlamı)
SINIF = 'CLASS %s\n    PUBLIC\n    METHOD F() AS I32\n        RETURN %d\n    END METHOD\nEND CLASS\n'
for soz in ('FINAL', 'SEALED'):
    for v in (1, 7, 42):
        ekle(soz, '%s ' % soz + SINIF % ('S%d' % v, v) + 'DIM c AS S%d = NEW S%d()\nPRINT c.F()' % (v, v), str(v), aciklama='%s sınıf kullanılabilir' % soz)
    for v in (2, 3):
        ekle(soz, '%s ' % soz + SINIF % ('T%d' % v, v) + 'CLASS C%d EXTENDS T%d\n    PUBLIC\nEND CLASS\nPRINT 1' % (v, v), contains='ERROR',
             aciklama='olumsuz: %s sınıftan türetilemez' % soz)
# ABSTRACT bir SINIF kısıtıdır (`ABSTRACT CLASS`); `ABSTRACT METHOD` yüzeyde yoktur, soyut davranış VIRTUAL + OVERRIDE ile yazılır.
ABS_SRC = 'ABSTRACT CLASS Sekil\n    PUBLIC\n    VIRTUAL METHOD Alan() AS I32\n        RETURN 0\n    END METHOD\nEND CLASS\nCLASS Kare EXTENDS Sekil\n    PUBLIC\n    OVERRIDE METHOD Alan() AS I32\n        RETURN %d\n    END METHOD\nEND CLASS\n'
for v in (4, 9, 16):
    ekle('ABSTRACT', ABS_SRC % v + 'DIM k AS Kare = NEW Kare()\nPRINT k.Alan()', str(v))
for s in ('DIM s AS Sekil = NEW Sekil()\nPRINT 1', 'DIM s AS Sekil = NEW Sekil()\nPRINT s.Alan()'):
    ekle('ABSTRACT', ABS_SRC % 1 + s, contains='ERROR', aciklama='olumsuz: soyut sınıf örneklenemez')
KORU = 'CLASS Taban\n    PROTECTED\n    x AS I32\n    PUBLIC\n    METHOD Kur(v AS I32)\n        x = v\n    END METHOD\nEND CLASS\nCLASS Alt EXTENDS Taban\n    PUBLIC\n    METHOD Oku() AS I32\n        RETURN x\n    END METHOD\nEND CLASS\n'
for v in (3, 11, 25):
    ekle('PROTECTED', KORU + 'DIM a AS Alt = NEW Alt()\na.Kur(%d)\nPRINT a.Oku()' % v, str(v), aciklama='PROTECTED alt sınıftan erişilir')
for s in ('DIM a AS Alt = NEW Alt()\nPRINT a.x', 'DIM t AS Taban = NEW Taban()\nt.x = 5\nPRINT 1'):
    ekle('PROTECTED', KORU + s, contains='ERROR', aciklama='olumsuz: PROTECTED dışarıdan erişilmez')
for v in (5, 8):
    ekle('READONLY', 'CLASS Ro\n    PUBLIC\n    READONLY v AS I32 = %d\nEND CLASS\nDIM r AS Ro = NEW Ro()\nPRINT r.v' % v, str(v))
    ekle('READONLY', 'CLASS Ro\n    PUBLIC\n    READONLY v AS I32 = %d\nEND CLASS\nDIM r AS Ro = NEW Ro()\nr.v = 1\nPRINT r.v' % v, contains='ERROR',
         aciklama='olumsuz: READONLY alan değiştirilemez')
for v in (2, 6):
    ekle('MUTABLE', 'CLASS Mu\n    PUBLIC\n    MUTABLE v AS I32\nEND CLASS\nDIM m AS Mu = NEW Mu()\nm.v = %d\nPRINT m.v' % v, str(v))
    ekle('IMMUTABLE', 'IMMUTABLE CLASS Im\n    PUBLIC\n    v AS I32 = %d\nEND CLASS\nDIM i AS Im = NEW Im()\nPRINT i.v' % v, str(v))
    ekle('IMMUTABLE', 'IMMUTABLE CLASS Im\n    PUBLIC\n    v AS I32 = %d\nEND CLASS\nDIM i AS Im = NEW Im()\ni.v = 1\nPRINT i.v' % v, contains='ERROR',
         aciklama='olumsuz: IMMUTABLE nesne değiştirilemez')
OPR = 'CLASS V\n    PUBLIC\n    x AS I32\n    OPERATOR + (b AS V) AS V\n        DIM r AS V = NEW V()\n        r.x = x + b.x\n        RETURN r\n    END OPERATOR\nEND CLASS\n'
for a, b in [(1, 2), (10, 20), (-3, 3)]:
    ekle('OPERATOR', OPR + 'DIM a AS V = NEW V()\nDIM b AS V = NEW V()\na.x = %d\nb.x = %d\nDIM c AS V = a + b\nPRINT c.x' % (a, b), str(a + b),
         aciklama='OPERATOR + aşırı yükleme')
for v in (4, 9):
    ekle('PROPERTY', 'CLASS Kutu\n    PUBLIC\n    PROPERTY Deger AS I32 GET SET\nEND CLASS\nDIM k AS Kutu = NEW Kutu()\nk.Deger = %d\nPRINT k.Deger * 2' % v, str(2 * v))
for v in (3, 6):
    ekle('OBJECT', 'CLASS N\n    PUBLIC\n    v AS I32 = %d\nEND CLASS\nDIM o AS OBJECT = NEW N()\nPRINT INSTANCEOF(o, N)' % v, '-1', aciklama='OBJECT her sınıf örneğini tutar')

# ---------------------------------------------------------------- 14. dış komut seçenekleri (SHELL)
for k, t in enumerate(['UXB_A', 'merhaba', 'x1', 'satir', 'ABC123', 'uXBasic', 'test', 'cikti', 'ok', 'son']):
    ekle('OUTVAR', 'DIM c AS STRING\nSHELL "cmd /c echo %s" OUTVAR c\nPRINT TRIM(c)' % t, t, motorlar='MIR x64',
         aciklama='OUTVAR standart çıktıyı yakalar (Windows yerel yollar)')
for k in range(10):
    ekle('CODEVAR', 'DIM k AS I32\nSHELL "cmd /c exit %d" CODEVAR k\nPRINT k' % k, str(k), motorlar='MIR x64', aciklama='CODEVAR çıkış kodu')
for t in ('hata1', 'uyari', 'E42', 'stderr', 'x', 'yy', 'zzz', 'son', 'bir', 'iki', 'uc', 'dort', 'bes', 'alti'):
    # (echo x)1>&2: parantez, cmd'nin "echo x 1>&2" yazımında metne eklediği sondaki boşluğu önler
    ekle('ERRVAR', 'DIM e AS STRING\nSHELL "cmd /c (echo %s)1>&2" ERRVAR e\nPRINT TRIM(e)', t, motorlar='MIR x64', aciklama='ERRVAR hata çıktısını yakalar')
# en az 5 sn: makine yükündeyken cmd'nin açılışı tek başına 1-2 sn sürebilir (1000/2000 ms paralel koşuda zaman aşımı verdi)
for ms in (5000, 6000, 7000, 10000, 20000, 30000, 12000, 14000, 15000, 25000, 60000, 45000, 8000, 9000):
    ekle('TIMEOUT', 'DIM c AS STRING\nSHELL "cmd /c echo T" TIMEOUT %d OUTVAR c\nPRINT TRIM(c)' % ms, 'T', motorlar='MIR x64',
         aciklama='TIMEOUT süresi içinde biten komut normal sonuç verir')

# ---------------------------------------------------------------- 15. DEF ailesi (harfe göre varsayılan tip)
for soz, tip, deger, bek in [('DEFINT', 'I32', '7', '7'), ('DEFLNG', 'I32', '7', '7'), ('DEFSNG', 'F32', '1.5', '1.5'),
                             ('DEFDBL', 'F64', '2.25', '2.25'), ('DEFSTR', 'STRING', '"abc"', 'abc'), ('DEFBYT', 'I8', '-100', '-100'),
                             ('DEFEXT', 'F80', '0.5', '0.5')]:
    ekle(soz, '%s Z\nZsayi = %s\nPRINT Zsayi' % (soz, deger), bek, aciklama='%s: Z ile başlayan bildirimsiz ad %s olur' % (soz, tip))
    ekle(soz, '%s A-C\nBdeg = %s\nPRINT Bdeg' % (soz, deger), bek)
    if soz != 'DEFINT':
        ekle(soz, '%s Q\nDIM Qx AS I32 = 4\nPRINT Qx' % soz, '4', aciklama='açık DIM, DEF varsayılanını ezer')
    if soz == 'DEFLNG':
        ekle(soz, '%s Z\nZsayi = 3000000000\nPRINT Zsayi' % soz,
             contains='integer literal out of range', aciklama='olumsuz: DEFLNG örtük I32 sınırını aşamaz (S-814)')
    if soz == 'DEFBYT':
        ekle(soz, '%s Z\nZsayi = 200\nPRINT Zsayi' % soz,
             contains='integer literal out of range', aciklama='olumsuz: DEFBYT örtük I8 sınırını aşamaz (S-814)')

# ---------------------------------------------------------------- 16. görev grubu, dosya boyu
for n in (1, 3):
    src = ('THREAD Kare(v AS I32) AS I32\n    RETURN v * v\nEND THREAD\nDIM g AS TASKGROUP\nDIM t(%d) AS TASK OF I32\nDIM k AS I32\n'
           'FOR k = 1 TO %d\n    t(k) = SPAWN Kare(k)\n    g.ADD(t(k))\nNEXT\ng.JOIN()\nDIM s AS I32\nFOR k = 1 TO %d\n    s = s + t(k).RESULT\nNEXT\nPRINT s'
           % (n, n, n))
    ekle('TASKGROUP', src, str(sum(k * k for k in range(1, n + 1))), aciklama='TASKGROUP: ADD ile eklenen görevler JOIN ile beklenir')
for n in range(1, 10):
    src = ('OPEN "ak_lof_%d.txt" FOR OUTPUT AS #3\nFOR i AS I32 = 1 TO %d\n    PRINT #3, "abc"\nNEXT\nCLOSE #3\n'
           'OPEN "ak_lof_%d.txt" FOR INPUT AS #3\nPRINT LOF(3) >= %d\nCLOSE #3' % (n, n, n, 4 * n))
    ekle('LOF', src, '-1', motorlar='MIR x64', aciklama='LOF dosya boyu: her satır en az 4 bayt (abc + satır sonu)')


# ---------------------------------------------------------------- yaz
def yaz():
    os.makedirs(EXP, exist_ok=True)
    for fn in os.listdir(KOK):
        if fn.startswith('ak_') and fn.endswith('.uxb'): os.remove(os.path.join(KOK, fn))
    for fn in os.listdir(EXP):
        if fn.startswith('ak_'): os.remove(os.path.join(EXP, fn))
    for soz, ad, src, bek, cont, mot, acik in TESTLER:
        bas = "' Anahtar sözcük kapsam testi: %s%s\n" % (soz, (' — ' + acik) if acik else '')
        open(os.path.join(KOK, ad + '.uxb'), 'w', encoding='utf-8', newline='\r\n').write(bas + src + '\n')
        if bek is not None:
            open(os.path.join(EXP, ad + '.txt'), 'w', encoding='utf-8', newline='\r\n').write(bek + '\n')
        if cont is not None:
            open(os.path.join(EXP, ad + '.contains.txt'), 'w', encoding='utf-8', newline='\r\n').write('ALL=%s\n' % cont)
            # Her olumsuz üretimin çıkış kodu açıkça sözleşmeye yazılır.
            # S-819 READONLY/IMMUTABLE ihlali derleme kodu 11, diğer retler 1'dir.
            rc = '11' if soz in ('READONLY', 'IMMUTABLE') and 'değiştirilemez' in acik else '1'
            open(os.path.join(EXP, ad + '.rc.txt'), 'w', encoding='utf-8', newline='\r\n').write('ALL=%s\n' % rc)
        # S-803/R2: engine scope is explicit for every generated test.  Native
        # only surfaces retain their deliberate MIR/x64 subset from ekle(); all
        # other tests name the four active product engines instead of relying on
        # a runner default that can silently drift.
        engine_scope = mot if mot is not None else URUN
        open(os.path.join(EXP, ad + '.engines.txt'), 'w', encoding='utf-8', newline='\r\n').write(engine_scope + '\n')
    say = {}
    for t in TESTLER: say[t[0]] = say.get(t[0], 0) + 1
    print('üretilen test:', len(TESTLER), '| sözcük:', len(say), '| olumsuz:', sum(1 for t in TESTLER if t[4] is not None))
    return say


if __name__ == '__main__':
    if '--liste' in sys.argv:
        say = {}
        for t in TESTLER: say[t[0]] = say.get(t[0], 0) + 1
        for k in sorted(say): print(k, say[k])
    else:
        yaz()
