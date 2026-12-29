import os, subprocess, sys, json, re
kok = os.getcwd()
d = os.path.join(os.environ['TEMP'], 'uxb_g1'); os.makedirs(d, exist_ok=True)
P = {
 's213': 'PRINT 5 + "a"',
 's225': 'SUB P(x AS I32)\n    PRINT x\nEND SUB\nP("a")',
 's226': 'SUB P(x AS I32)\n    PRINT x\nEND SUB\nP(2.5)',
 's459': 'PRINT 2.5 + "a"',
 's425': 'DIM x AS I32 = 3\nPRINT +x\nDIM b AS BOOLEAN = TRUE\nPRINT !b',
 's426': 'PRINT -(1 < 2)\nPRINT (1 < 2) * 3',
 's218': 'DIM a AS LONG = 1\nPRINT a',
 's377': 'DIM p AS PTR TO I32\nPRINT 1',
 's214': 'DIM g AS BIGINT = 1\nFOR i AS I32 = 1 TO 25\n    g = g * i\nNEXT i\nPRINT g',
 's415': 'DIM f AS F128 = 1.5\nPRINT f',
 's416': 'DIM b AS BIGF = 2\nPRINT b',
 's166': 'FUNCTION F() AS I32\n    RETURN "x"\nEND FUNCTION\nPRINT F()',
}
P.update({
 'a_dim25': 'DIM a AS I32 = 2.5\nPRINT a',
 'a_bool': 'PRINT I32(1 < 2) * 3',
 'a_bigi': 'DIM g AS BIGI = 1\nFOR i AS I32 = 1 TO 25\n    g = g * i\nNEXT i\nPRINT g',
 'a_bigf': 'DIM b AS BIGF = 2\nPRINT b + 1',
 'a_int': 'DIM a AS INTEGER = 1\nDIM b AS DOUBLE = 2\nPRINT a; " "; b',
 'a_strp': 'FUNCTION G(x AS STRING) AS I32\n    RETURN LEN(x)\nEND FUNCTION\nPRINT G(5)',
})
P.update({
 's327': "/' blok\n yorum '/\nPRINT 1",
 's328': "? 5",
 's326': "CONST N = 4\nDIM d(N - 1) AS I32\nd(3) = 9\nPRINT d(3)",
 's385': "DIM d(3) AS I32\nd(1) = 5\nERASE d\nPRINT d(1)",
 's362w': 'DIM f AS I32 = FREEFILE()\nOPEN "g2_t.txt" FOR OUTPUT AS #f\nWRITE #f, 1, "a"\nPRINT #f, "satir"\nCLOSE #f\nOPEN "g2_t.txt" FOR INPUT AS #f\nDIM s AS STRING\nLINE INPUT #f, s\nPRINT s\nLINE INPUT #f, s\nPRINT s\nCLOSE #f\nKILL "g2_t.txt"\nPRINT "son"',
 's362d': 'MKDIR "g2_kl"\nNAME "g2_kl" AS "g2_k2"\nPRINT DIR("g2_k2")\nRMDIR "g2_k2"\nPRINT "son"',
 's550': "DATA 10, 20, 30\nDIM a AS I32\nREAD a\nPRINT a\nREAD a\nPRINT a\nRESTORE\nREAD a\nPRINT a",
 's303': 'DIM f AS I32 = FREEFILE()\nOPEN "g2_n.txt" FOR OUTPUT AS #f\nPRINT #f, "2.5"\nCLOSE #f\nOPEN "g2_n.txt" FOR INPUT AS #f\nDIM x AS F64\nINPUT #f, x\nCLOSE #f\nPRINT x * 2\nKILL "g2_n.txt"',
 's434': 'DIM f AS I32 = FREEFILE()\nTRY\n    OPEN "yok_dosya_g2.txt" FOR INPUT AS #f\n    PRINT "acildi"\nCATCH\n    PRINT "hata"\nEND TRY\nPRINT "son"',
 's494': 'DIM f AS I32 = FREEFILE()\nOPEN "g2_i.txt" FOR OUTPUT AS #f\nPRINT #f, "3 4"\nCLOSE #f\nOPEN "g2_i.txt" FOR INPUT AS #f\nDIM a AS I32\nDIM b AS I32\nINPUTF #f, a, b\nCLOSE #f\nPRINT a + b\nKILL "g2_i.txt"',
})
P['erase0']='DIM v(3) AS I32\nv(1) = 5\nPRINT UBOUND(v)\nREDIM v(-1) AS I32\nPRINT LBOUND(v); " "; UBOUND(v)\nREDIM v(2) AS I32\nPRINT v(1); " "; UBOUND(v)'
sec = sys.argv[1:] or list(P)
for k in sec:
    f = os.path.join(d, k + '.uxb')
    open(f, 'w', encoding='utf-8').write(P[k] + '\n')
    r = subprocess.run([sys.executable, 'tools/test_arayuzu/uxb_test_arayuzu.py', '--uxb', os.environ.get('UXB', 'bin/uxb_claude_a18u.exe'),
        '--runtime', os.path.join(kok, 'build/runtime/claude_s849'), 'program', f, '--motorlar', 'MIR,x64,JS,WASM'],
        capture_output=True, text=True, encoding='utf-8', errors='replace')
    satir = []
    for l in r.stdout.splitlines():
        m = re.match(r'^--- (\w+) \w+ \(rc=(-?\d+)', l)
        if m: satir.append('|' + m.group(1) + ' rc' + m.group(2) + ':'); continue
        if re.search(r'^\s+at |Geçmiş|derleyici:|INFO:', l) or not l.strip(): continue
        satir.append(l.strip()[:90])
    print('==', k, ' '.join(satir)[:600])
