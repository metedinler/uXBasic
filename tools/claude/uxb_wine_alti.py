#!/usr/bin/env python3
"""uXBasic alti motor koşucusu (Wine; hedef Windows x64). tests/turkce_ad/run_tests.py vaka sözleşmesinin aynısı:
cases.json ya da expected/<ad>.txt, .engines.txt (ENGINE=run/reject[:metin]), .contains.txt, .stdin.txt.
Kullanim: alti.py <aday> <test_klasoru> [--engines AST,MIR,...] [--jobs N] [--only a,b]"""
import argparse, json, os, re, shutil, subprocess, tempfile, hashlib, glob
from concurrent.futures import ThreadPoolExecutor
PFX = '/home/claude/.wine'; ROOT = PFX + '/drive_c/uxb'
ENGINES = ['AST', 'MIR', 'x64', 'AST-x64', 'JS', 'WASM']
ENV = {k: v for k, v in os.environ.items() if not k.startswith('MALLOC_') and k != 'TMPDIR'}
ENV.update(WINEDEBUG='-all', WINEPREFIX=PFX, UXB_NATIVE_RUNTIME_DIR='C:\\uxb\\build\\runtime\\std')
def w(u):
    u = os.path.abspath(u); pre = PFX + '/drive_c/'
    return 'C:\\' + u[len(pre):].replace('/', '\\') if u.startswith(pre) else 'Z:' + u.replace('/', '\\')
def norm(t): return '\n'.join(s.strip() for s in t.replace('\r', '').splitlines() if s.strip() and not s.startswith(('INFO:', 'WARN:')))
def raw_stdout(t):
    t = t.replace('\r\n', '\n'); suf = 'INFO: Execution completed successfully\n'
    if t.endswith(suf): t = t[:-len(suf)]
    return ''.join(l for l in t.splitlines(keepends=True) if not l.startswith(('INFO:', 'WARN:')))
def run(cmd, cwd, stdin=None, env=None, timeout=120):
    try:
        p = subprocess.run([str(c) for c in cmd], cwd=cwd, env=env or ENV, input=stdin.encode() if stdin else None, capture_output=True, timeout=timeout)
        return p.returncode, p.stdout.decode('utf-8', 'replace'), p.stderr.decode('utf-8', 'replace')
    except subprocess.TimeoutExpired: return -999, '', 'TIMEOUT'
def load_cases_kv(td):
    # tests/kv_kapanis/run_kv_kapanis_tests.ps1 sozlesmesi: varsayilan alti motor, engines bosluklu liste,
    # contains = alt metin (cikis kodu sarti yok), rc.txt = MOTOR=kod.
    def harita(p):
        h = {}
        if os.path.exists(p):
            for ln in open(p, encoding='utf-8-sig'):
                m = re.match(r'^\s*([^=]+)=(.*)$', ln.rstrip('\r\n'))
                if m: h[m.group(1).strip()] = m.group(2)
        return h
    cases = {}
    for src in sorted(glob.glob(os.path.join(td, '*.uxb'))):
        n = os.path.basename(src)[:-4]; e = os.path.join(td, 'expected', n)
        eng = open(e + '.engines.txt', encoding='utf-8-sig').read().split() if os.path.exists(e + '.engines.txt') else list(ENGINES)
        con = harita(e + '.contains.txt')
        if 'ALL' in con:
            for m in eng: con.setdefault(m, con['ALL'])
        cases[n] = dict(kv=True, engines=eng, contains=con, rc={k: v.strip() for k, v in harita(e + '.rc.txt').items()},
                        output=open(e + '.txt', encoding='utf-8-sig').read().strip().replace('\r', '') if os.path.exists(e + '.txt') else '')
    return cases
def load_cases(td):
    m = os.path.join(td, 'cases.json')
    if os.path.isfile(m): return json.load(open(m, encoding='utf-8-sig'))
    cases = {}
    for src in sorted(glob.glob(os.path.join(td, '*.uxb'))):
        n = os.path.basename(src)[:-4]; e = os.path.join(td, 'expected', n)
        c = {'output': open(e + '.txt', encoding='utf-8-sig').read().strip().replace('\r', '') if os.path.exists(e + '.txt') else ''}
        if os.path.exists(e + '.engines.txt'):
            ls = [l.strip() for l in open(e + '.engines.txt', encoding='utf-8-sig') if l.strip() and not l.lstrip().startswith('#')]
            if all('=' in l for l in ls):
                modes = dict.fromkeys(ENGINES[:4], 'run'); modes.update(l.split('=', 1) for l in ls)
                c['engines'] = list(modes); c['errors'] = {k: v.partition(':')[2] or 'ERROR:' for k, v in modes.items() if v.startswith('reject')}
            else: c['engines'] = ' '.join(ls).split()
        else: c['engines'] = ENGINES[:4]
        if os.path.exists(e + '.contains.txt'):
            c.setdefault('errors', {}).update(l.rstrip('\r\n').split('=', 1) for l in open(e + '.contains.txt', encoding='utf-8-sig') if '=' in l)
        if os.path.exists(e + '.stdin.txt'): c['stdin'] = open(e + '.stdin.txt', encoding='utf-8-sig').read()
        cases[n] = c
    return cases
def native_build(comp, src, work, extra):
    rc, o, e = run(['wine', w(comp), 'bld', w(src), '-o', 'program.exe'] + extra + ['--out-root', w(work + '/build')], work)
    out = o + e
    m = re.search(r'build tamamlandi: (.+)', out)
    if rc == 0 and m:
        p = m.group(1).strip(); return rc, out, (p if re.match(r'^[A-Za-z]:', p) else w(work + '/' + p))
    # Wine cmd ayni oturumda yeni yazilan uxb_loader_probe.exe'yi bulamiyor (Wine dizin onbellegi). Bu, ureticinin hatasi
    # degildir: yalniz bu durumda link_program.bat yeni bir cmd ile yeniden kosulur; diger her basarisizlik oldugu gibi kalir.
    for so in glob.glob(work + '/build/*/exe/x64_build/build_all.stderr.txt'):
        d = os.path.dirname(so)
        txt = open(so, errors='replace').read() + open(d + '/build_all.stdout.txt', errors='replace').read()
        if "Can't recognize" in txt and 'uxb_loader_probe.exe' in txt:
            rc2, o2, e2 = run(['wine', 'cmd', '/c', w(d + '/link_program.bat')], d)
            if rc2 == 0 and os.path.exists(d + '/program.exe'):
                return 0, out + '\n[wine-probe-retry ok]', w(d + '/program.exe')
    return rc or 1, out, None
def run_case(comp, td, name, case, eng):
    src = os.path.join(td, name + '.uxb'); work = tempfile.mkdtemp(prefix='alti_', dir=ROOT + '/build/claude_tmp')
    stdin = case.get('stdin'); env = dict(ENV); env.update({k: str(v) for k, v in case.get('environment', {}).items()})
    steps = []
    if eng in ('AST', 'MIR'):
        steps.append(run(['wine', w(comp), 'run', w(src)] + (['--interpreter-backend', 'MIR'] if eng == 'MIR' else []) + ['--out-root', w(work + '/build')], work, stdin, env))
    elif eng in ('x64', 'AST-x64'):
        rc, out, exe = native_build(comp, src, work, ['--x64-mode', 'AST'] if eng == 'AST-x64' else [])
        steps.append((rc, out, ''))
        if exe: steps.append(run(['wine', exe], work, stdin, env))
    elif eng == 'JS':
        steps.append(run(['wine', w(comp), 'jsw', w(src), '--js-out', w(work + '/program.js'), '--out-root', w(work + '/build')], work, stdin, env))
        if steps[-1][0] == 0: steps.append(run(['node', work + '/program.js'], work, stdin, env))
    else:
        steps.append(run(['wine', w(comp), 'wat', w(src), '--emit-wasm', '--wat-out', w(work + '/program.wat'), '--wasm-out', w(work + '/program.wasm'),
                          '--wat2wasm=' + w(ROOT + '/tools/wabt/bin/wat2wasm.exe'), '--out-root', w(work + '/build')], work, stdin, env))
        if steps[-1][0] == 0: steps.append(run(['node', work + '/run_wasm.js'], work, stdin, env))
    rc, o, e = steps[-1]
    actual = norm(o + '\n' + e)
    if case.get('kv'):
        ok = (case['contains'][eng] in actual) if eng in case['contains'] else (actual == case['output'])
        if ok and eng in case['rc']: ok = str(rc) == case['rc'][eng]
        shutil.rmtree(work, ignore_errors=True)
        return dict(case=name, engine=eng, passed=bool(ok), actual=actual + f' (rc={rc})', exits=[s[0] for s in steps])
    needle = case.get('errors', {}).get(eng, case.get('errors', {}).get('ALL', case.get('error')))
    matches = raw_stdout(o) == case['raw_stdout'] if 'raw_stdout' in case else actual == case.get('output', '')
    ok = (rc not in (0, -999) and needle.casefold() in actual.casefold()) if needle else (all(s[0] == 0 for s in steps) and matches)
    if ok or not os.environ.get("ALTI_KEEP"): shutil.rmtree(work, ignore_errors=True)
    return dict(case=name, engine=eng, passed=bool(ok), actual=actual, exits=[s[0] for s in steps])
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('comp'); ap.add_argument('tdir'); ap.add_argument('--engines'); ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--only'); ap.add_argument('--json'); ap.add_argument('--kv', action='store_true')
    a = ap.parse_args()
    comp = ROOT + f'/build/compilers/{a.comp}/uxb.exe'; td = a.tdir if a.tdir.startswith('/') else ROOT + '/' + a.tdir
    os.makedirs(ROOT + '/build/claude_tmp', exist_ok=True)
    cases = load_cases_kv(td) if a.kv else load_cases(td); only = set(a.only.split(',')) if a.only else None; ef = set(a.engines.split(',')) if a.engines else None
    tasks = [(n, c, e) for n, c in cases.items() if not only or n in only for e in (sorted(ef, key=ENGINES.index) if ef else c.get('engines', ENGINES))]
    with ThreadPoolExecutor(a.jobs) as p: res = list(p.map(lambda t: run_case(comp, td, *t), tasks))
    for r in res: print(('PASS' if r['passed'] else 'FAIL') + f" {r['engine']}/{r['case']}" + ('' if r['passed'] else ': ' + r['actual'].replace('\n', ' | ')[:300]))
    ok = sum(r['passed'] for r in res); print(f'Toplam: {len(res)}   PASS: {ok}   FAIL: {len(res) - ok}')
    if a.json: json.dump(dict(compiler=a.comp, sha256=hashlib.sha256(open(comp, 'rb').read()).hexdigest(), tests=a.tdir, results=res), open(a.json, 'w'), indent=1, ensure_ascii=False)
if __name__ == '__main__':
    main()
