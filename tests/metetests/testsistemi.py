#!/usr/bin/env python3
"""uXBasic test arayüzü (2026-12-17, Claude) — görsel (tkinter) ve komut satırı (VS Code).

Ne yapar
  * Test PAKETLERİ: tests/ altındaki koşucu betiklerini (run*.ps1) seçip sırayla koşar,
    çıktıyı canlı gösterir, her paketin Toplam/PASS/FAIL özetini tablo yapar.
  * MOTOR MATRİSİ: kv biçimindeki bir test klasörünü (<klasor>/*.uxb + <klasor>/expected/)
    altı motorda (AST, MIR, x64, AST-x64, JS, WASM) koşar; her program x motor hücresine
    GEÇTİ / KALDI / — yazar; bir satıra tıklayınca kaynak, beklenen ve her motorun gerçek
    çıktısı alt alta görünür. Sonuç JSON / CSV / HTML olarak kaydedilir.
  * TEK PROGRAM: herhangi bir .uxb dosyasını seçilen motorlarda çalıştırıp çıktıları gösterir.

Motor komutları ve beklenti kuralları tests/kv_kapanis/run_kv_kapanis_tests.ps1 ile aynıdır:
  expected/<ad>.txt (birebir), <ad>.contains.txt (MOTOR=metin, ALL=metin), <ad>.rc.txt (MOTOR=kod),
  <ad>.engines.txt (motor listesi). INFO/WARN ve boş satırlar karşılaştırmadan önce atılır.

Komut satırı (VS Code terminali):
  python tools/test_arayuzu/uxb_test_arayuzu.py                       # pencereli arayüz
  python tools/test_arayuzu/uxb_test_arayuzu.py derleyiciler          # bin altındaki uxb exe'leri
  python tools/test_arayuzu/uxb_test_arayuzu.py paketler              # bilinen koşucu betikleri
  python tools/test_arayuzu/uxb_test_arayuzu.py paket kv_kapanis cli_redesign --uxb bin/uxb_claude_a15o.exe
  python tools/test_arayuzu/uxb_test_arayuzu.py matris tests/anahtar_kapsam --motorlar MIR,x64,JS,WASM --paralel 6 --html rapor.html
  python tools/test_arayuzu/uxb_test_arayuzu.py program ornek.uxb --motorlar AST,MIR,x64
Ortak seçenekler (alt komuttan ÖNCE yazılır): --uxb <exe> (yoksa bin altındaki en yeni uxb_claude_*.exe,
  o da yoksa bin/uxb.exe), --runtime <klasor> (UXB_NATIVE_RUNTIME_DIR; yoksa build/runtime/claude_s788 varsa o).
Çıkış kodu: hepsi geçtiyse 0, en az bir KALDI varsa 1, kullanım hatası 2.
"""
import argparse, concurrent.futures as cf, csv, glob, html, json, os, re, shutil, subprocess, sys, tempfile, threading, time
import datetime, difflib, hashlib, queue, uuid
from pathlib import Path

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
MOTORLAR = ['AST', 'MIR', 'x64', 'AST-x64', 'JS', 'WASM']
URUN_MOTORLARI = ['MIR', 'x64', 'JS', 'WASM']
DONMUS = {'AST', 'AST-x64'}           # S-803: dondurulmuş, geliştirilmiyor (emekli değil)
SURE = 300
DURUMLAR = ('GECTI', 'KALDI', 'YOK', 'BLOKE', 'IPTAL')
TEST_UZANTILARI = {'.uxb', '.bas'}
TEST_DISLA = {'expected', '_expected', '_meta', '_runners', '__pycache__', '.git', 'build', 'reports', 'bin'}


# ------------------------------------------------------------------ ortam
def derleyiciler():
    yol = sorted(glob.glob(os.path.join(REPO, 'bin', 'uxb*.exe')), key=os.path.getmtime, reverse=True)
    return [p for p in yol if os.path.isfile(p)]


def varsayilan_uxb():
    c = [p for p in derleyiciler() if os.path.basename(p).lower().startswith('uxb_claude_')]
    if c: return c[0]
    p = os.path.join(REPO, 'bin', 'uxb.exe')
    return p if os.path.isfile(p) else (derleyiciler() or [''])[0]


def varsayilan_runtime():
    if os.environ.get('UXB_NATIVE_RUNTIME_DIR'): return os.environ['UXB_NATIVE_RUNTIME_DIR']
    p = os.path.join(REPO, 'build', 'runtime', 'claude_s788')
    return p if os.path.isdir(p) else ''


def node_yolu():
    return shutil.which('node') or ''


def wat2wasm_yolu():
    p = os.path.join(REPO, 'tools', 'wabt', 'bin', 'wat2wasm.exe')
    return p if os.path.isfile(p) else ''


# ------------------------------------------------------------------ çalıştırma
def surec_durdur(p):
    """Windows'ta alt süreçleri de durdurmayı dene; diğer ortamda takılı ana süreci öldür."""
    if p.poll() is not None: return
    if os.name == 'nt':
        try:
            subprocess.run(['taskkill', '/PID', str(p.pid), '/T', '/F'], stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, timeout=10, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        except (OSError, subprocess.TimeoutExpired): pass
    if p.poll() is None:
        try: p.kill()
        except OSError: pass


def kos(arglist, cwd, ortam, sure=SURE, durdur=None):
    """(çıktı, çıkış kodu, zaman aşımı mı)"""
    try:
        if durdur is not None and durdur.is_set(): return 'IPTAL', -3, False
        p = subprocess.Popen(arglist, cwd=cwd, env=ortam, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        bas = time.monotonic()
        while True:
            try:
                o, _ = p.communicate(timeout=0.2)
                return o.decode('utf-8', errors='replace'), p.returncode, False
            except subprocess.TimeoutExpired as e:
                iptal = durdur is not None and durdur.is_set()
                if iptal or time.monotonic() - bas >= sure:
                    surec_durdur(p)
                    try: o, _ = p.communicate(timeout=5)
                    except subprocess.TimeoutExpired: o = e.stdout or b''; p.stdout.close()
                    return o.decode('utf-8', errors='replace'), -3 if iptal else -1, not iptal
    except OSError as e:
        return 'BASLATILAMADI: %s' % e, -2, False


def norm(s, ham=False):
    s = s.replace('\r', '')
    sat = [l for l in s.split('\n') if l.strip() and (ham or not re.match(r'^(INFO|WARN)', l))]
    return '\n'.join(sat)


def motor_calistir(motor, prog, uxb, runtime='', sure=SURE, durdur=None):
    """Bir programı bir motorda çalıştırır. Dönen: dict(cikti, rc, sure_sn)."""
    t0 = time.time()
    ortam = dict(os.environ)
    if runtime: ortam['UXB_NATIVE_RUNTIME_DIR'] = runtime
    work = tempfile.mkdtemp(prefix='uxbta_')
    rc = None; za = False; ham = []
    def calis(args):
        o, kod, zaman = kos(args, work, ortam, sure, durdur)
        ham.append({'komut': args, 'cikti': o, 'rc': kod})
        return o, kod, zaman
    try:
        prog = os.path.abspath(prog)
        if motor == 'AST':
            o, rc, za = calis([uxb, 'run', prog]); out = norm(o)
        elif motor == 'MIR':
            o, rc, za = calis([uxb, 'run', prog, '--interpreter-backend', 'MIR']); out = norm(o)
        elif motor in ('x64', 'AST-x64'):
            ek = ['--x64-mode', 'AST'] if motor == 'AST-x64' else []
            exe = os.path.join(work, 'out_%s.exe' % motor)
            o, rc, za = calis([uxb, 'bld', prog] + ek + ['-o', exe])
            if os.path.isfile(exe) and rc == 0 and not za:
                o, rc, za = calis([exe]); out = norm(o)
            else:
                out = 'BUILDFAIL: ' + norm(o, True)
        elif motor == 'JS':
            node = node_yolu()
            if not node: return {'cikti': 'BUILDFAIL: node bulunamadi', 'rc': None, 'sure_sn': 0.0, 'altyapi': 'BLOKE', 'ham': ham}
            js = os.path.join(work, 'p.js')
            o, rc, za = calis([uxb, 'jsw', prog, '--js-out', js])
            if rc == 0 and not za and os.path.isfile(js):
                o, rc, za = calis([node, js]); out = norm(o)
            else:
                out = 'BUILDFAIL: ' + norm(o)
        elif motor == 'WASM':
            node, w2w = node_yolu(), wat2wasm_yolu()
            if not node or not w2w: return {'cikti': 'BUILDFAIL: node ya da wat2wasm bulunamadi', 'rc': None, 'sure_sn': 0.0, 'altyapi': 'BLOKE', 'ham': ham}
            wd = os.path.join(work, 'wasm'); os.makedirs(wd, exist_ok=True)
            o, rc, za = calis([uxb, 'wat', prog, '--emit-wasm', '--wasm-out', os.path.join(wd, 'p.wasm'),
                             '--wat-out', os.path.join(wd, 'p.wat'), '--wat2wasm=' + w2w])
            if rc == 0 and not za and os.path.isfile(os.path.join(wd, 'p.wasm')) and os.path.isfile(os.path.join(wd, 'run_wasm.js')):
                o, rc, za = calis([node, os.path.join(wd, 'run_wasm.js')]); out = norm(o)
            else:
                out = 'BUILDFAIL: ' + norm(o)
        else:
            return {'cikti': 'bilinmeyen motor %s' % motor, 'rc': None, 'sure_sn': 0.0}
        if za: out = 'ZAMAN-ASIMI\n' + out
        altyapi = 'IPTAL' if rc == -3 else 'BLOKE' if za or rc in (-2, None) or (rc == 0 and out.startswith('BUILDFAIL:')) else ''
        return {'cikti': out, 'rc': rc, 'sure_sn': round(time.time() - t0, 2), 'altyapi': altyapi, 'ham': ham}
    finally:
        shutil.rmtree(work, ignore_errors=True)


def harita(yol):
    h = {}
    if os.path.isfile(yol):
        for ln in Path(yol).read_text(encoding='utf-8-sig').splitlines():
            m = re.match(r'^\s*([^=]+)=(.*)$', ln.rstrip('\r\n'))
            if m: h[m.group(1).strip()] = m.group(2)
    return h


def beklenti(prog):
    kok = os.path.dirname(prog); ad = os.path.splitext(os.path.basename(prog))[0]
    e = os.path.join(kok, 'expected')
    ef = os.path.join(e, ad + '.engines.txt')
    motorlar = Path(ef).read_text(encoding='utf-8-sig').split() if os.path.isfile(ef) else list(MOTORLAR)
    xf = os.path.join(e, ad + '.txt')
    birebir = Path(xf).read_text(encoding='utf-8-sig').strip().replace('\r', '') if os.path.isfile(xf) else ''
    icerir = harita(os.path.join(e, ad + '.contains.txt'))
    if 'ALL' in icerir:
        for m in motorlar: icerir.setdefault(m, icerir['ALL'])
    kodlar = harita(os.path.join(e, ad + '.rc.txt'))
    if 'ALL' in kodlar:
        for m in motorlar: kodlar.setdefault(m, kodlar['ALL'])
    return {'motorlar': motorlar, 'birebir': birebir, 'tam_var': os.path.isfile(xf), 'icerir': icerir, 'rc': kodlar,
            'var': os.path.isfile(xf) or bool(icerir) or bool(kodlar)}


def degerlendir(motor, sonuc, bek):
    out = sonuc['cikti']
    if motor in bek['icerir']:
        ok = bek['icerir'][motor] in out; ne = 'içerir: ' + bek['icerir'][motor]
    elif bek['tam_var']:
        ok = out == bek['birebir']; ne = bek['birebir']
    else:
        ok = motor in bek['rc']; ne = '(yalnız çıkış kodu)'
    kod = bek['rc'].get(motor, '0').strip()
    if str(sonuc['rc']) != kod:
        ok = False; ne += '  (çıkış kodu %s beklendi)' % kod
    return ok, ne


def klasor_programlari(klasor, filtre='', recursive=False):
    kok = Path(klasor)
    if not kok.is_dir(): return []
    p = []
    for dizin, dirs, files in os.walk(kok, followlinks=False):
        dirs[:] = [d for d in dirs if recursive and d.lower() not in TEST_DISLA and not d.startswith('.')]
        for f in files:
            yol = Path(dizin) / f
            if yol.suffix.lower() in TEST_UZANTILARI and not yol.is_symlink() and filtre.replace('\\','/').lower() in yol.relative_to(kok).as_posix().lower():
                p.append(str(yol.resolve()))
    return sorted(p, key=str.casefold)


def goreli(yol):
    try: return Path(yol).resolve().relative_to(Path(REPO).resolve()).as_posix()
    except ValueError: return str(Path(yol).resolve())


def sha(yol):
    try:
        h = hashlib.sha256()
        with open(yol, 'rb') as f:
            for b in iter(lambda: f.read(1024*1024), b''): h.update(b)
        return h.hexdigest()
    except (OSError, TypeError): return None


def beklenti_dosyalari(prog):
    p = Path(prog)
    return [p.parent / 'expected' / (p.stem + s) for s in ('.txt', '.contains.txt', '.rc.txt', '.engines.txt')]


def test_kimligi(prog):
    return {'kaynak_sha256': sha(prog), 'beklenti_sha256': {p.name: sha(p) for p in beklenti_dosyalari(prog)}}


def test_sonucu(prog, motor, bek, uxb, runtime, durdur=None):
    kimlik = test_kimligi(prog)
    r = {'program': goreli(prog), 'yol': prog, 'motor': motor, 'beklenen': '', 'cikti': '', 'rc': None,
         'sure_sn': 0, 'ham': [], **kimlik}
    if motor not in bek['motorlar']:
        return dict(r, durum='YOK', beklenen='Bu motor beklenti listesinde yok; çalıştırılmadı')
    s = motor_calistir(motor, prog, uxb, runtime, durdur=durdur)
    r.update(s)
    if s.get('altyapi'):
        return dict(r, durum=s['altyapi'], beklenen='Altyapı, süre aşımı veya iptal; doğrulanmadı')
    if kimlik != test_kimligi(prog):
        return dict(r, durum='BLOKE', beklenen='Kaynak/beklenti koşu sırasında değişti')
    if not (bek['tam_var'] or motor in bek['icerir'] or motor in bek['rc']):
        return dict(r, durum='YOK', beklenen='Bu motor için doğrulanabilir beklenti yok; gerçek çıktı ve rc kaydedildi')
    ok, ne = degerlendir(motor, s, bek)
    return dict(r, durum='GECTI' if ok else 'KALDI', beklenen=ne)


def matris_kos(klasor, motorlar, uxb, runtime, paralel=4, filtre='', geri=None, durdur=None, recursive=False, programlar=None):
    """Döner: liste[dict(program, motor, durum, beklenen, cikti, rc, sure_sn)]. durum: GECTI/KALDI/YOK."""
    isler = []
    for prog in (klasor_programlari(klasor, filtre, recursive) if programlar is None else programlar):
        bek = beklenti(prog)
        for m in motorlar:
            isler.append((prog, m, bek))
    sonuc = []

    def tek(is_):
        prog, m, bek = is_
        if durdur is not None and durdur.is_set():
            return dict(program=goreli(prog), yol=prog, motor=m, durum='IPTAL', beklenen='Koşu iptal edildi', cikti='', rc=None, sure_sn=0, **test_kimligi(prog))
        return test_sonucu(prog, m, bek, uxb, runtime, durdur)

    with cf.ThreadPoolExecutor(max_workers=max(1, paralel)) as ex:
        for f in cf.as_completed([ex.submit(tek, i) for i in isler]):
            r = f.result()
            sonuc.append(r)
            if geri: geri(r, len(sonuc), len(isler))
    return sonuc


def ozet(sonuc):
    o = {}
    for m in MOTORLAR:
        for r in sonuc:
            if r['motor'] == m:
                d = o.setdefault(m, dict.fromkeys(DURUMLAR, 0)); d[r['durum']] += 1
    return o


# ------------------------------------------------------------------ paketler
def paketler():
    """Bilinen koşucu betikleri: (ad, betik yolu, ek argümanlar)."""
    bul = []
    tum = os.path.join(REPO, 'tests', 'uxb_test.ps1')       # S-772 tek test girişi: katalogdaki bütün paketler
    if os.path.isfile(tum):
        bul.append(('TUM_PAKETLER', tum, []))
        bul.append(('TUM_PAKETLER_ZORLA', tum, ['-Zorla']))
    for p in sorted(glob.glob(os.path.join(REPO, 'tests', '*', 'run*.ps1'))):
        ad=os.path.basename(os.path.dirname(p))
        if any(x[0]==ad for x in bul): ad += ' / ' + os.path.basename(p)
        bul.append((ad, p, []))
    kv = os.path.join(REPO, 'tests', 'kv_kapanis', 'run_kv_kapanis_tests.ps1')
    if os.path.isfile(kv):
        for k in ('anahtar_kapsam',):
            if os.path.isdir(os.path.join(REPO, 'tests', k)):
                bul.append((k, kv, ['-Kok', os.path.join('tests', k)]))
    # Var olan iki xtestx koşucusu; manifest yoksa listede sahte hazır paket gösterme.
    xt = Path(REPO) / 'xtestx'
    src = xt / '_runners' / 'run_xtestx_source_tests.py'
    exp = Path(REPO) / 'run_xtestx_expected_tests.py'
    if src.is_file() and (xt / '_meta' / 'active_tests.json').is_file():
        bul.append(('xtestx / kaynak-faz manifesti', str(src), ['--root', REPO, '--tests', 'xtestx']))
    if exp.is_file() and (xt / 'generated_expected_surface' / '_expected' / 'expected_manifest.json').is_file():
        for m in ('AST', 'MIR'):
            bul.append(('xtestx / beklenti manifesti / ' + m, str(exp), ['--root', REPO, '--tests', 'xtestx', '--backend', m]))
    return bul


def komut_kos(arg, ortam, satir=None, durdur=None, timeout=3600):
    """Canlı log + süre/iptal. Bir okuyucu thread, sessiz süreçte dahi iptal çalışır."""
    t0 = time.monotonic(); satirlar = []; q = queue.Queue(); iptal = False; zaman = False
    try:
        if durdur is not None and durdur.is_set():
            return {'rc': None, 'durum': 'IPTAL', 'log': '', 'sure_sn': 0, 'komut': arg}
        p = subprocess.Popen(arg, cwd=REPO, env=ortam, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    except OSError as e:
        return {'rc': None, 'durum': 'BLOKE', 'log': str(e), 'sure_sn': 0, 'komut': arg}
    def oku():
        try:
            for b in iter(p.stdout.readline, b''): q.put(b.decode('utf-8', errors='replace').rstrip('\r\n'))
        finally: q.put(None)
    threading.Thread(target=oku, daemon=True).start()
    son = False; bitis = None
    while not son or p.poll() is None:
        if not (iptal or zaman):
            iptal = durdur is not None and durdur.is_set()
            zaman = time.monotonic() - t0 >= timeout
            if iptal or zaman:
                surec_durdur(p); bitis = time.monotonic() + 5
        if bitis and time.monotonic() >= bitis: break
        try: s = q.get(timeout=0.15)
        except queue.Empty: continue
        if s is None: son = True; continue
        satirlar.append(s)
        if satir: satir(s)
    try: p.wait(timeout=5)
    except subprocess.TimeoutExpired: surec_durdur(p)
    if son: p.stdout.close()
    return {'rc': p.poll(), 'durum': 'IPTAL' if iptal else 'BLOKE' if zaman or p.poll() is None else 'TAMAMLANDI' if p.returncode == 0 else 'HATA',
            'log': '\n'.join(satirlar), 'sure_sn': round(time.monotonic()-t0, 2), 'komut': arg}


def paket_kos(betik, ek, uxb, runtime, satir=None, paralel=0, durdur=None):
    ortam = dict(os.environ)
    if runtime: ortam['UXB_NATIVE_RUNTIME_DIR'] = runtime
    arg = ([sys.executable, betik, '--uxb', uxb] if betik.lower().endswith('.py') else ['pwsh', '-NoProfile', '-File', betik, '-Uxb', uxb]) + ek
    if paralel and os.path.basename(betik) == 'run_kv_kapanis_tests.ps1': arg += ['-Paralel', str(paralel)]
    r = komut_kos(arg, ortam, satir, durdur)
    metin = r['log']; tp = pa = fa = onbellek = 0; kanit = 'Özet bulunamadı'; satirlar = []
    m = re.findall(r'Toplam:\s*(\d+)\s+PASS:\s*(\d+)\s+FAIL:\s*(\d+)', metin)
    if m:
        tp, pa, fa = map(int, m[-1])
        kanit = 'Koşucu özeti'
    else:
        m = re.findall(r'SONUC:\s*(\d+)\s+gecti,\s*(\d+)\s+kaldi', metin)
        if m:
            pa, fa = map(int, m[-1]); tp = pa + fa
            kanit = 'Koşucu özeti'
        else:
            # uxb_test.ps1 paket satırları "[PASS]" / "[FAIL]" / "[ZAMAN_ASIMI]" / "[ONBELLEK]" biçimindedir
            pa = len(re.findall(r'^\s*\[?PASS\b', metin, re.M))
            fa = len(re.findall(r'^\s*\[?(FAIL|ZAMAN_ASIMI)\b', metin, re.M)); tp = pa + fa
            onbellek = len(re.findall(r'^\s*\[?ONBELLEK\b', metin, re.M))
            if tp or onbellek: kanit = 'Log satırları; test sayısı değilse paket sayısı olabilir'
    # Eski xtestx koşucularının kendi JSON/CSV sonuçlarını kullan; yeniden test motoru yazma.
    for match in re.finditer(r'(?m)^\{', metin):
        try: data, _ = json.JSONDecoder().raw_decode(metin[match.start():])
        except ValueError: continue
        if not isinstance(data, dict): continue
        schema = data.get('schema')
        if schema == 'uxb-expected-run-summary-1':
            tp, pa, fa = (data.get(k, 0) for k in ('total', 'pass', 'fail')); csv_p = data.get('results_csv', '')
        elif schema == 'uxb-xtestx-run-summary-1':
            tp, pa, fa = (data.get(k, 0) for k in ('total_steps', 'pass_count', 'fail_count')); csv_p = os.path.join(data.get('report_dir', ''), 'xtestx_results.csv')
        else: continue
        kanit = 'Eski xtestx koşucusunun bildirimi; faz/negatif test ayrımı korunur, bağımsız doğrulama değildir'
        try:
            cp = Path(csv_p).resolve(); cp.relative_to((Path(REPO) / 'reports').resolve())
            with cp.open(encoding='utf-8-sig', newline='') as f: satirlar = list(csv.DictReader(f))
            if len(satirlar) != tp: kanit += '; satır sayısı uyuşmuyor'
        except (OSError, ValueError): kanit += '; CSV okunamadı'
    supheli = any(re.search(r'TIMEOUT|RUNNER_ERROR', str(s.get('detail',''))+' '+str(s.get('note','')),re.I) for s in satirlar)
    r.update(toplam=tp, gecti=pa, kaldi=fa, onbellek=onbellek, kanit=kanit, satirlar=satirlar)
    # Sıfır test veya önbellek: doğrulanmış başarı olarak gösterme.
    if r['durum'] == 'TAMAMLANDI':
        r['durum'] = 'KALDI' if fa else 'BILDIRILDI' if tp and pa == tp and not onbellek and not supheli and 'CSV okunamadı' not in kanit and 'satır sayısı uyuşmuyor' not in kanit else 'DOGRULANMADI'
    return r


# ------------------------------------------------------------------ raporlar
def kaydet_json(sonuc, yol, bilgi):
    json.dump({'bilgi': bilgi, 'ozet': ozet(sonuc), 'sonuc': sonuc}, open(yol, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def kaydet_csv(sonuc, yol):
    with open(yol, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['program', 'motor', 'durum', 'beklenen', 'cikti', 'rc', 'sure_sn'])
        for r in sonuc: w.writerow([r['program'], r['motor'], r['durum'], r['beklenen'], r['cikti'], r['rc'], r['sure_sn']])


def kaydet_html(sonuc, yol, bilgi):
    motorlar = [m for m in MOTORLAR if any(r['motor'] == m for r in sonuc)]
    prog = sorted({r['program'] for r in sonuc})
    hucre = {(r['program'], r['motor']): r for r in sonuc}
    oz = ozet(sonuc)
    renk = {'GECTI': '#1b7f3b', 'KALDI': '#b3261e', 'YOK': '#8a8a8a', 'BLOKE': '#b36b00', 'IPTAL': '#8a8a8a'}
    isaret = {'GECTI': '✓', 'KALDI': '✗', 'YOK': '—', 'BLOKE': 'BLOKE', 'IPTAL': 'İPTAL'}
    h = ['<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><title>uXBasic motor matrisi</title><style>',
         'body{font-family:Segoe UI,Arial,sans-serif;margin:24px;color:#1f1f1f}table{border-collapse:collapse;font-size:13px}',
         'th,td{border:1px solid #d0d0d0;padding:4px 8px;text-align:left}th{background:#f3f3f3;position:sticky;top:0}',
         'td.h{text-align:center;font-weight:600}details{margin:2px 0}pre{background:#f7f7f7;padding:6px;margin:4px 0;white-space:pre-wrap}',
         '.ozet td{text-align:right}</style></head><body>',
         '<h1>uXBasic motor matrisi</h1><p>%s</p>' % html.escape(' · '.join('%s: %s' % kv for kv in bilgi.items())),
         '<table class="ozet"><tr><th>Motor</th><th>Geçti</th><th>Kaldı</th><th>Beklenti yok</th><th>Oran</th></tr>']
    for m in motorlar:
        d = oz.get(m, {}); g, k = d.get('GECTI', 0), d.get('KALDI', 0)
        h.append('<tr><td style="text-align:left">%s%s</td><td>%d</td><td>%d</td><td>%d</td><td>%s</td></tr>' % (
            m, ' (dondurulmuş)' if m in DONMUS else '', g, k, d.get('YOK', 0), ('%%%.1f' % (100.0 * g / (g + k))) if g + k else '—'))
    h.append('</table><h2>Programlar</h2><table><tr><th>Program</th>%s</tr>' % ''.join('<th>%s</th>' % m for m in motorlar))
    for p in prog:
        h.append('<tr><td>%s</td>' % html.escape(p))
        for m in motorlar:
            r = hucre.get((p, m))
            if not r: h.append('<td></td>'); continue
            h.append('<td class="h" style="color:%s" title="%s">%s</td>' % (renk[r['durum']], html.escape(r['cikti'][:300]), isaret[r['durum']]))
        h.append('</tr>')
    h.append('</table><h2>Kalanların ayrıntısı</h2>')
    for r in sonuc:
        if r['durum'] != 'KALDI': continue
        h.append('<details><summary>%s — %s</summary><b>Beklenen</b><pre>%s</pre><b>Gelen</b> (rc=%s)<pre>%s</pre></details>' % (
            html.escape(r['program']), r['motor'], html.escape(r['beklenen']), r['rc'], html.escape(r['cikti'])))
    h.append('</body></html>')
    open(yol, 'w', encoding='utf-8').write('\n'.join(h))


# ------------------------------------------------------------------ komut satırı
def kosu_bilgisi(uxb, runtime, **ek):
    return dict(tarih=datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
                derleyici=goreli(uxb) if uxb else '', derleyici_sha256=sha(uxb), runtime=runtime,
                runtime_sha256=sha(Path(runtime) / 'uxb_runtime.dll') if runtime else None, **ek)


def gecmis_dizini(): return Path(REPO) / 'reports' / 'test_arayuzu'


def gecmis_kaydet(tur, bilgi, sonuc):
    d = gecmis_dizini(); d.mkdir(parents=True, exist_ok=True)
    p = d / (datetime.datetime.now().strftime('%Y%m%d_%H%M%S') + '_' + uuid.uuid4().hex[:10] + '.json')
    veri = {'schema': 'uxb-test-arayuzu-2', 'tur': tur, 'bilgi': bilgi, 'sonuc': sonuc}
    tmp = p.with_suffix('.tmp')
    tmp.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding='utf-8'); os.replace(tmp, p)
    return p


def rapor_oku(p):
    veri = json.loads(Path(p).read_text(encoding='utf-8-sig'))
    if veri.get('schema') == 'uxb-test-arayuzu-2': return veri
    if isinstance(veri.get('sonuc'), list) and 'bilgi' in veri: return dict(veri, tur='matris')
    raise ValueError('Bu dosya test arayüzü JSON raporu değil')


def karsilastir(a, b):
    if a['tur'] != b['tur']: return 'Farklı koşu türleri; test hücreleri doğrudan karşılaştırılamaz.'
    def dizin(v):
        d = {}
        for r in v['sonuc']:
            if v['tur'] in ('matris', 'program'):
                key = (goreli(r['yol']) if r.get('yol') else r.get('program'), r.get('motor'))
                d[key] = r
            else:
                key = (r.get('ad', ''),)
                d[key] = r
                for s in r.get('satirlar', []):
                    d[(r.get('ad',''), s.get('source',''), s.get('phase',''), s.get('id',''))] = {'durum': s.get('status'), 'rc': s.get('rc'), 'cikti': s.get('detail', s.get('note',''))}
                if not r.get('satirlar'):
                    for ln in r.get('log','').splitlines():
                        m = re.match(r'^\s*(PASS|FAIL)\s+(.+?)\s*$', ln)
                        if m: d[(r.get('ad',''), m.group(2))] = {'durum': m.group(1), 'cikti': ''}
        return d
    x,y = dizin(a),dizin(b); h = ['ÖNCE: ' + json.dumps(a.get('bilgi',{}), ensure_ascii=False), 'SONRA: ' + json.dumps(b.get('bilgi',{}), ensure_ascii=False), '']
    toplam = {'eklendi':0,'eksik':0,'degisti':0,'ayni':0}
    for k in sorted(x.keys() | y.keys(), key=str):
        if k not in x: toplam['eklendi']+=1; h.append('YENİ ' + str(k)); continue
        if k not in y: toplam['eksik']+=1; h.append('YENİ KOŞUDA YOK ' + str(k)); continue
        l,r = x[k],y[k]
        fields = ['durum','rc','kaynak_sha256','beklenti_sha256','beklenen','toplam','gecti','kaldi','onbellek','betik_sha256','komut']
        diff = [f for f in fields if l.get(f)!=r.get(f)]
        lo,ro = l.get('cikti', l.get('log','')),r.get('cikti',r.get('log',''))
        if diff or lo != ro:
            toplam['degisti']+=1; h.append('\nFARK ' + str(k))
            for f in diff: h.append(f'  {f}: {l.get(f)} -> {r.get(f)}')
            if lo != ro: h.extend(difflib.unified_diff(str(lo).splitlines(),str(ro).splitlines(),fromfile='önce',tofile='sonra',lineterm=''))
        else: toplam['ayni']+=1
    h.insert(0, ' | '.join(f'{k}: {v}' for k,v in toplam.items()) + '\n')
    if a['bilgi'].get('derleyici_sha256') != b['bilgi'].get('derleyici_sha256'): h.insert(1, 'Derleyici SHA-256 farklı; sonuçlar farklı ikililere ait.')
    if not a['bilgi'].get('derleyici_sha256') or not b['bilgi'].get('derleyici_sha256'): h.insert(1, 'En az bir raporda derleyici hash yok; ikili kimliği doğrulanamaz.')
    return '\n'.join(h)


def araclar():
    """Birinci taraf araçları listele; otomatik çalıştırma yok."""
    kok = Path(REPO); atla = TEST_DISLA | {'third_party','node_modules','freebasic-1.10.1-win64','wabt','__pycache__','uxotcc_final_release'}
    ext = {'.py','.ps1','.bat','.cmd','.js','.mjs','.exe'}
    yollar = [p for p in kok.iterdir() if p.is_file() and p.suffix.lower() in ext]
    for ad in ('tools','tool_py','tooly','tool'):
        for d, dirs, files in os.walk(kok/ad,followlinks=False):
            dirs[:] = [x for x in dirs if x.lower() not in atla and not x.startswith('.')]
            yollar.extend(Path(d)/f for f in files if Path(f).suffix.lower() in ext)
    return sorted({goreli(p) for p in yollar if not p.is_symlink() and p.resolve() != Path(__file__).resolve()}, key=str.casefold)


def arac_komutu(yol, args):
    p = Path(yol).resolve(); p.relative_to(Path(REPO).resolve())
    if not p.is_file(): raise ValueError('Araç dosyası yok')
    ext = p.suffix.lower()
    if ext == '.py': return [sys.executable, str(p), *args]
    if ext == '.ps1': return ['pwsh','-NoProfile','-File',str(p),*args]
    if ext in ('.js','.mjs'): return ['node',str(p),*args]
    if ext == '.exe': return [str(p),*args]
    if ext in ('.bat','.cmd') and os.name == 'nt':
        # cmd.exe özel karakterlerini/çift tırnakları kabul etme; ayrı literal argümanlar.
        if any(re.search(r'[&|<>^%!"\r\n]', x) for x in [str(p), *args]): raise ValueError('BAT/CMD argümanında kabuk özel karakteri var; PowerShell terminalinde elle çalıştırın.')
        cmd = '"' + ' '.join('"'+x+'"' for x in [str(p),*args]) + '"'
        return ['cmd.exe','/d','/v:off','/s','/c',cmd]
    raise ValueError('Desteklenmeyen araç uzantısı: ' + ext)


def dosya_kaydet(yol, yazi, beklenen_sha, bom=False, newline='\n'):
    p = Path(yol); p.resolve().relative_to(Path(REPO).resolve())
    mevcut = sha(p)
    if (p.exists() and mevcut is None) or mevcut != beklenen_sha: raise ValueError('Dosya okunamadı veya başka yerde değişti; yeniden açın.')
    raw = yazi.replace('\r\n','\n').replace('\r','\n').replace('\n', newline).encode('utf-8-sig' if bom else 'utf-8')
    p.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=p.parent, prefix='.uxbedit_', delete=False) as f: f.write(raw); tmp = f.name
    try: os.replace(tmp,p)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)


def cli(argv):
    ap = argparse.ArgumentParser(prog='uxb_test_arayuzu', description='uXBasic test arayüzü — komut satırı')
    ap.add_argument('--uxb', default='', help='derleyici exe (varsayılan: bin altındaki en yeni uxb_claude_*.exe)')
    ap.add_argument('--runtime', default=None, help='UXB_NATIVE_RUNTIME_DIR (varsayılan build/runtime/claude_s788)')
    alt = ap.add_subparsers(dest='komut')
    alt.add_parser('derleyiciler', help='bin altındaki uxb exe dosyaları')
    alt.add_parser('paketler', help='koşucu betikli test paketleri')
    pk = alt.add_parser('paket', help='bir ya da birkaç paketi koşar'); pk.add_argument('adlar', nargs='+')
    pk.add_argument('--paralel', type=int, default=0, help='kv biçimli paketlerde paralel program sayısı')
    mt = alt.add_parser('matris', help='kv biçimli klasörü motor matrisiyle koşar'); mt.add_argument('klasor')
    mt.add_argument('--motorlar', default=','.join(MOTORLAR)); mt.add_argument('--paralel', type=int, default=4)
    mt.add_argument('--filtre', default=''); mt.add_argument('--json', default=''); mt.add_argument('--csv', default='')
    mt.add_argument('--recursive', action='store_true', help='Alt klasörleri de tara (xtestx için)')
    mt.add_argument('--html', default=''); mt.add_argument('--sessiz', action='store_true', help='yalnız KALDI satırlarını yaz')
    pr = alt.add_parser('program', help='tek programı motorlarda çalıştırır'); pr.add_argument('dosya')
    pr.add_argument('--motorlar', default=','.join(MOTORLAR))
    a = ap.parse_args(argv)
    if not a.komut: ap.print_help(); return 2
    uxb = os.path.abspath(a.uxb) if a.uxb else varsayilan_uxb()
    runtime = varsayilan_runtime() if a.runtime is None else a.runtime
    if a.komut == 'derleyiciler':
        v = varsayilan_uxb()
        for p in derleyiciler():
            print('%s  %s  %s' % (time.strftime('%Y-%m-%d %H:%M', time.localtime(os.path.getmtime(p))), '*' if p == v else ' ', os.path.relpath(p, REPO)))
        return 0
    if a.komut == 'paketler':
        for ad, b, ek in paketler(): print('%-34s %s %s' % (ad, os.path.relpath(b, REPO), ' '.join(ek)))
        return 0
    if not os.path.isfile(uxb): print('HATA: derleyici yok: %s' % uxb); return 2
    print('derleyici:', os.path.relpath(uxb, REPO), '| runtime:', runtime or '-')
    if a.komut == 'paket':
        bil = {ad: (b, ek) for ad, b, ek in paketler()}; kotu = 0
        kayit = []
        for ad in a.adlar:
            if ad not in bil: print('HATA: paket yok: %s (liste için: paketler)' % ad); return 2
        for ad in a.adlar:
            b, ek = bil[ad]; print('=== %s' % ad)
            r = paket_kos(b, ek, uxb, runtime, satir=print, paralel=a.paralel)
            kayit.append(dict(r, ad=ad, betik_sha256=sha(b)))
            print('=== %s: toplam %s, geçti %s, kaldı %s, %ss (rc=%s)' % (ad, r['toplam'], r['gecti'], r['kaldi'], r['sure_sn'], r['rc']))
            if r['durum'] != 'BILDIRILDI' or r['rc'] != 0: kotu += 1
        print('Geçmiş:', gecmis_kaydet('paket',kosu_bilgisi(uxb,runtime,paketler=a.adlar),kayit))
        return 1 if kotu else 0
    motorlar = [m.strip() for m in a.motorlar.split(',') if m.strip()]
    if not motorlar: print('HATA: en az bir motor gerekli'); return 2
    yanlis = [m for m in motorlar if m not in MOTORLAR]
    if yanlis: print('HATA: bilinmeyen motor: %s (geçerli: %s)' % (', '.join(yanlis), ', '.join(MOTORLAR))); return 2
    if a.komut == 'program':
        if not os.path.isfile(a.dosya): print('HATA: program yok: %s' % a.dosya); return 2
        bek = beklenti(os.path.abspath(a.dosya)); kotu = 0; kayit = []
        for m in motorlar:
            s = test_sonucu(os.path.abspath(a.dosya), m, bek, uxb, runtime); kayit.append(s)
            durum = s['durum']; kotu += durum != 'GECTI'
            print('--- %s %s (rc=%s, %ss)\n%s' % (m, durum, s['rc'], s['sure_sn'], s['cikti']))
        print('Geçmiş:', gecmis_kaydet('program',kosu_bilgisi(uxb,runtime,motorlar=motorlar),kayit))
        return 1 if kotu else 0
    klasor = os.path.abspath(a.klasor)
    if not klasor_programlari(klasor, a.filtre, a.recursive): print('HATA: klasörde .uxb/.bas yok: %s' % klasor); return 2

    def geri(r, i, n):
        if not a.sessiz or r['durum'] == 'KALDI':
            print('[%d/%d] %-6s %-8s %s' % (i, n, r['durum'], r['motor'], r['program']))
            if r['durum'] == 'KALDI':
                print('        beklenen: %s\n        gelen   : %s' % (r['beklenen'].replace('\n', ' | ')[:300], r['cikti'].replace('\n', ' | ')[:300]))
    bilgi = kosu_bilgisi(uxb,runtime,klasor=goreli(klasor),motorlar=motorlar,filtre=a.filtre,recursive=a.recursive)
    sonuc = matris_kos(klasor, motorlar, uxb, runtime, a.paralel, a.filtre, geri, recursive=a.recursive)
    print('==================== ÖZET ====================')
    for m, d in ozet(sonuc).items():
        print('%-8s geçti %4d  kaldı %4d  beklenti yok %4d  bloke %4d  iptal %4d%s' % (m, d['GECTI'], d['KALDI'], d['YOK'], d['BLOKE'], d['IPTAL'], '  (dondurulmuş)' if m in DONMUS else ''))
    print('Geçmiş:', gecmis_kaydet('matris',bilgi,sonuc))
    if a.json: kaydet_json(sonuc, a.json, bilgi); print('JSON:', a.json)
    if a.csv: kaydet_csv(sonuc, a.csv); print('CSV:', a.csv)
    if a.html: kaydet_html(sonuc, a.html, bilgi); print('HTML:', a.html)
    return 1 if not sonuc or any(r['durum'] != 'GECTI' for r in sonuc) else 0


# ------------------------------------------------------------------ görsel arayüz
def arayuz():
    import queue, tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    kok = tk.Tk(); kok.title('uXBasic test arayüzü'); kok.geometry('1280x820')
    kuyruk = queue.Queue(); durdur = threading.Event()
    mesgul = False; son_bilgi = {}; son_rapor = None
    st = ttk.Style()
    try: st.theme_use('vista')
    except tk.TclError: pass

    ust = ttk.Frame(kok, padding=6); ust.pack(fill='x')
    ttk.Label(ust, text='Derleyici:').pack(side='left')
    uxb_v = tk.StringVar(value=varsayilan_uxb())
    ttk.Combobox(ust, textvariable=uxb_v, width=70, values=derleyiciler()).pack(side='left', padx=4)
    ttk.Button(ust, text='Seç…', command=lambda: uxb_v.set(filedialog.askopenfilename(initialdir=os.path.join(REPO, 'bin'), filetypes=[('exe', '*.exe')]) or uxb_v.get())).pack(side='left')
    ttk.Label(ust, text='  Runtime:').pack(side='left')
    rt_v = tk.StringVar(value=varsayilan_runtime()); ttk.Entry(ust, textvariable=rt_v, width=40).pack(side='left', padx=4)
    ttk.Button(ust, text='■ Durdur', command=durdur.set).pack(side='right')
    durum_v = tk.StringVar(value='Hazır'); ttk.Label(kok, textvariable=durum_v, anchor='w', padding=(8, 2)).pack(fill='x', side='bottom')
    ilerle = ttk.Progressbar(kok, mode='determinate'); ilerle.pack(fill='x', side='bottom', padx=8)

    nb = ttk.Notebook(kok); nb.pack(fill='both', expand=True, padx=6, pady=6)

    def baslat(tur, bilgi, is_):
        nonlocal mesgul
        if mesgul: messagebox.showwarning('Koşu sürüyor', 'Önce mevcut koşunun bitmesini bekleyin.'); return False
        mesgul = True; durdur.clear(); durum_v.set('ÇALIŞIYOR — ' + tur)
        def worker():
            kayit = []
            hata = ''
            try: is_(kayit)
            except Exception as e: hata = f'{type(e).__name__}: {e}'
            bilgi['iptal'] = durdur.is_set(); bilgi['hata'] = hata
            try: yol = gecmis_kaydet(tur, bilgi, kayit)
            except Exception as e: yol = None; hata += ' / Rapor yazılamadı: ' + str(e)
            kuyruk.put(('bitis',tur,yol,hata,bilgi))
        threading.Thread(target=worker, daemon=True).start(); return True

    def bos_mu():
        if mesgul: messagebox.showwarning('Koşu sürüyor', 'Aynı anda yalnız tek koşu; önce bekleyin.'); return False
        return True

    def derleyici_secili():
        if not Path(uxb_v.get()).is_file(): messagebox.showwarning('Derleyici','Geçerli uxb.exe seçin.'); return False
        return True

    # ---- Motor matrisi
    f1 = ttk.Frame(nb, padding=6); nb.add(f1, text='Motor matrisi')
    s1 = ttk.Frame(f1); s1.pack(fill='x')
    ttk.Label(s1, text='Test klasörü:').pack(side='left')
    kl_v = tk.StringVar(value=os.path.join(REPO, 'tests', 'anahtar_kapsam'))
    ttk.Entry(s1, textvariable=kl_v, width=60).pack(side='left', padx=4)
    ttk.Button(s1, text='Seç…', command=lambda: kl_v.set(filedialog.askdirectory(initialdir=REPO) or kl_v.get())).pack(side='left')
    ttk.Label(s1, text='  Ad süzgeci:').pack(side='left'); fl_v = tk.StringVar(); ttk.Entry(s1, textvariable=fl_v, width=18).pack(side='left')
    ttk.Label(s1, text='  Paralel:').pack(side='left'); par_v = tk.IntVar(value=4); ttk.Spinbox(s1, from_=1, to=16, textvariable=par_v, width=4).pack(side='left')
    s1b = ttk.Frame(f1); s1b.pack(fill='x', pady=4)
    rec_v = tk.BooleanVar(value=False)
    def test_kok(ad): kl_v.set(os.path.join(REPO,ad)); rec_v.set(True)
    ttk.Button(s1b,text='tests',command=lambda:test_kok('tests')).pack(side='left')
    ttk.Button(s1b,text='xtestx',command=lambda:test_kok('xtestx')).pack(side='left')
    ttk.Checkbutton(s1b,text='Alt klasörler',variable=rec_v).pack(side='left',padx=4)
    s1b2 = ttk.Frame(f1); s1b2.pack(fill='x')
    mot_v = {m: tk.BooleanVar(value=(m in URUN_MOTORLARI)) for m in MOTORLAR}
    ttk.Label(s1b2, text='Motorlar:').pack(side='left')
    for m in MOTORLAR:
        ttk.Checkbutton(s1b2, text=m + (' (donmuş)' if m in DONMUS else ''), variable=mot_v[m]).pack(side='left', padx=3)
    yalniz_kalan = tk.BooleanVar(value=False)
    oz_v = tk.StringVar()
    sonuclar = []
    bol = ttk.Panedwindow(f1, orient='vertical')
    tf = ttk.Frame(bol)
    tablo = ttk.Treeview(tf, columns=['program'] + MOTORLAR, show='headings', selectmode='browse')
    tablo.heading('program', text='Program'); tablo.column('program', width=330)
    for m in MOTORLAR: tablo.heading(m, text=m); tablo.column(m, width=90, anchor='center')
    tablo.tag_configure('kalan', background='#fde8e6'); tablo.tag_configure('tam', background='#e8f5ec')
    ys = ttk.Scrollbar(tf, orient='vertical', command=tablo.yview); tablo.configure(yscrollcommand=ys.set)
    tablo.pack(side='left', fill='both', expand=True); ys.pack(side='right', fill='y')
    df = ttk.Frame(bol)
    ayr = tk.Text(df, wrap='none', font=('Consolas', 10)); ayr.pack(fill='both', expand=True)
    ayr.tag_configure('b', font=('Consolas', 10, 'bold')); ayr.tag_configure('k', foreground='#b3261e'); ayr.tag_configure('g', foreground='#1b7f3b')

    def tabloyu_doldur():
        tablo.delete(*tablo.get_children())
        hucre = {}
        for r in sonuclar: hucre.setdefault(r['program'], {})[r['motor']] = r
        isaret = {'GECTI': '✓ geçti', 'KALDI': '✗ KALDI', 'YOK': 'BELİRSİZ', 'BLOKE':'BLOKE','IPTAL':'İPTAL'}
        for p in sorted(hucre):
            d = hucre[p]; kalan = any(r['durum'] != 'GECTI' for r in d.values())
            if yalniz_kalan.get() and not kalan: continue
            tablo.insert('', 'end', iid=p, values=[p] + [isaret[d[m]['durum']] if m in d else '' for m in MOTORLAR],
                         tags=('kalan' if kalan else 'tam',))
        oz_v.set('   '.join('%s: %d G / %d K / %d B' % (m, d['GECTI'], d['KALDI'], d['YOK']+d['BLOKE']+d['IPTAL']) for m, d in ozet(sonuclar).items()))

    ttk.Checkbutton(s1b2, text='Sorunlu/belirsiz', variable=yalniz_kalan, command=tabloyu_doldur).pack(side='left', padx=8)
    ttk.Label(f1, textvariable=oz_v, font=('Segoe UI', 10, 'bold')).pack(fill='x')

    def ayrinti(_e=None):
        sec = tablo.selection()
        if not sec: return
        p = sec[0]; ayr.delete('1.0', 'end')
        satirlar = [r for r in sonuclar if r['program'] == p]
        if satirlar:
            try:
                ayr.insert('end', 'KAYNAK  %s\n' % satirlar[0]['yol'], 'b')
                ayr.insert('end', Path(satirlar[0]['yol']).read_text(encoding='utf-8-sig') + '\n')
            except OSError:
                pass
        for r in sorted(satirlar, key=lambda r: MOTORLAR.index(r['motor'])):
            ayr.insert('end', '\n── %s: %s  (rc=%s, %ss)\n' % (r['motor'], r['durum'], r['rc'], r['sure_sn']),
                       'g' if r['durum'] == 'GECTI' else 'k' if r['durum'] == 'KALDI' else 'b')
            ayr.insert('end', 'beklenen: %s\n' % r['beklenen'].replace('\n', ' | '))
            ayr.insert('end', 'gelen   : %s\n' % r['cikti'].replace('\n', ' | '))
    tablo.bind('<<TreeviewSelect>>', ayrinti)

    def matris_baslat():
        if not bos_mu() or not derleyici_secili(): return
        mot = [m for m in MOTORLAR if mot_v[m].get()]
        if not mot: messagebox.showwarning('Motor', 'En az bir motor seçin.'); return
        kl = kl_v.get(); rec = rec_v.get(); progs = klasor_programlari(kl, fl_v.get(), rec)
        if not progs: messagebox.showwarning('Klasör', 'Bu klasörde .uxb yok.'); return
        if not messagebox.askyesno('Koşu kapsamı', f'{len(progs)} kaynak × {len(mot)} motor. Kaynak dosyaları gerçekten çalıştırılacak; güvenilir testler seçili mi?\nManifestli faz testleri için Test paketleri sekmesini kullanın.'): return
        sonuclar.clear(); tabloyu_doldur()
        ilerle.configure(maximum=len(progs) * len(mot), value=0)
        uxb, rt, par, fl = os.path.abspath(uxb_v.get()), rt_v.get(), par_v.get(), fl_v.get()
        bilgi = kosu_bilgisi(uxb,rt,klasor=goreli(kl),motorlar=mot,filtre=fl,recursive=rec,program_sayisi=len(progs)); son_bilgi.clear(); son_bilgi.update(bilgi)

        def is_(kayit):
            def geri(r,i,n): kayit.append(r); kuyruk.put(('m',r,i,n))
            matris_kos(kl, mot, uxb, rt, par, fl, geri, durdur, recursive=rec, programlar=progs)
        baslat('matris',bilgi,is_)

    def kaydet():
        if not sonuclar: return
        yol = filedialog.asksaveasfilename(defaultextension='.html', filetypes=[('HTML', '*.html'), ('JSON', '*.json'), ('CSV', '*.csv')],
                                           initialfile='motor_matrisi_%s' % time.strftime('%Y%m%d_%H%M'))
        if not yol: return
        bilgi = dict(son_bilgi, kismi=mesgul)
        if yol.lower().endswith('.json'): kaydet_json(sonuclar, yol, bilgi)
        elif yol.lower().endswith('.csv'): kaydet_csv(sonuclar, yol)
        else: kaydet_html(sonuclar, yol, bilgi)
        durum_v.set('Kaydedildi: ' + yol)
    s1c = ttk.Frame(f1); s1c.pack(fill='x', pady=4)
    ttk.Button(s1c, text='▶ Matrisi koş', command=matris_baslat).pack(side='left')
    ttk.Button(s1c, text='Rapor kaydet (HTML/JSON/CSV)…', command=kaydet).pack(side='left', padx=6)
    def matris_duzenle():
        sec = tablo.selection()
        if sec:
            r = next((r for r in sonuclar if r['program'] == sec[0]), None)
            if r: editor_ac(r['yol'])
    ttk.Button(s1c,text='Seçili testi incele/düzenle',command=matris_duzenle).pack(side='left')
    bol.add(tf, weight=3); bol.add(df, weight=2); bol.pack(fill='both', expand=True)

    # ---- Test paketleri
    f2 = ttk.Frame(nb, padding=6); nb.add(f2, text='Test paketleri')
    sol = ttk.Frame(f2); sol.pack(side='left', fill='y')
    ttk.Label(sol, text='Paketler (çoklu seçim: Ctrl/Shift):').pack(anchor='w')
    pl = tk.Listbox(sol, selectmode='extended', width=38, height=28, exportselection=False); pl.pack(fill='y', expand=True)
    pk_liste = paketler()
    for ad, b, ek in pk_liste: pl.insert('end', ad)
    ttk.Label(sol, text='kv paralel:').pack(anchor='w'); kpar_v = tk.IntVar(value=6); ttk.Spinbox(sol, from_=0, to=16, textvariable=kpar_v, width=4).pack(anchor='w')
    sag = ttk.Frame(f2); sag.pack(side='left', fill='both', expand=True, padx=6)
    pt = ttk.Treeview(sag, columns=['paket', 'toplam', 'gecti', 'kaldi', 'sure','durum'], show='headings', height=8)
    for c, t, w in [('paket', 'Paket', 220), ('toplam', 'Toplam', 60), ('gecti', 'Bildirilen P', 80), ('kaldi', 'F', 50), ('sure', 'Süre (sn)', 70),('durum','Durum',120)]:
        pt.heading(c, text=t); pt.column(c, width=w, anchor='w' if c == 'paket' else 'e')
    pt.tag_configure('kalan', background='#fde8e6'); pt.tag_configure('tam', background='#e8f5ec')
    pt.pack(fill='x')
    log = tk.Text(sag, wrap='none', font=('Consolas', 9)); log.pack(fill='both', expand=True, pady=4)
    log.tag_configure('g', foreground='#1b7f3b'); log.tag_configure('k', foreground='#b3261e')

    def paket_baslat():
        if not bos_mu() or not derleyici_secili(): return
        sec = [pk_liste[i] for i in pl.curselection()]
        if not sec: messagebox.showwarning('Paket', 'Paket seçin.'); return
        log.delete('1.0', 'end'); pt.delete(*pt.get_children()); ilerle.configure(maximum=len(sec), value=0)
        uxb, rt, par = os.path.abspath(uxb_v.get()), rt_v.get(), kpar_v.get()

        def is_(kayit):
            for i, (ad, b, ek) in enumerate(sec):
                if durdur.is_set(): break
                kuyruk.put(('log', '===== %s' % ad))
                r = paket_kos(b, ek, uxb, rt, lambda s: kuyruk.put(('log', s)), par, durdur)
                kayit.append(dict(r,ad=ad,betik_sha256=sha(b)))
                kuyruk.put(('paket', ad, r, i + 1))
        baslat('paket',kosu_bilgisi(uxb,rt,paketler=[i[0] for i in sec]),is_)
    ttk.Button(sol, text='▶ Seçilenleri koş', command=paket_baslat).pack(fill='x', pady=6)
    ttk.Label(sol,text='TUM_PAKETLER: tests kataloğu.\nxtestx manifestleri mevcutsa ayrı paketler olarak görünür; Ctrl ile birlikte seçilebilir.',wraplength=220).pack(anchor='w')

    # ---- Tek program
    f3 = ttk.Frame(nb, padding=6); nb.add(f3, text='Tek program')
    s3 = ttk.Frame(f3); s3.pack(fill='x')
    pr_v = tk.StringVar(); ttk.Label(s3, text='Program:').pack(side='left'); ttk.Entry(s3, textvariable=pr_v, width=80).pack(side='left', padx=4)
    ttk.Button(s3, text='Seç…', command=lambda: pr_v.set(filedialog.askopenfilename(initialdir=os.path.join(REPO, 'tests'), filetypes=[('uXBasic', '*.uxb *.bas')]) or pr_v.get())).pack(side='left')
    s3b = ttk.Frame(f3); s3b.pack(fill='x', pady=4)
    tmot_v = {m: tk.BooleanVar(value=True) for m in MOTORLAR}
    for m in MOTORLAR: ttk.Checkbutton(s3b, text=m, variable=tmot_v[m]).pack(side='left', padx=3)
    tek_t = tk.Text(f3, wrap='none', font=('Consolas', 10)); tek_t.pack(fill='both', expand=True)
    tek_t.tag_configure('b', font=('Consolas', 10, 'bold')); tek_t.tag_configure('k', foreground='#b3261e'); tek_t.tag_configure('g', foreground='#1b7f3b')

    def tek_baslat():
        if not bos_mu() or not derleyici_secili(): return
        p = pr_v.get()
        if not os.path.isfile(p): messagebox.showwarning('Program', 'Program dosyası seçin.'); return
        tek_t.delete('1.0', 'end'); tek_t.insert('end', Path(p).read_text(encoding='utf-8-sig', errors='replace') + '\n', 'b')
        mot = [m for m in MOTORLAR if tmot_v[m].get()]; bek = beklenti(os.path.abspath(p)); uxb, rt = os.path.abspath(uxb_v.get()), rt_v.get()
        if not mot: messagebox.showwarning('Motor','En az bir motor seçin.'); return
        ilerle.configure(maximum=len(mot),value=0)

        def is_(kayit):
            for i,m in enumerate(mot,1):
                if durdur.is_set(): break
                s = test_sonucu(os.path.abspath(p),m,bek,uxb,rt,durdur); kayit.append(s)
                kuyruk.put(('tek',m,s,s['durum'],i))
        baslat('program',kosu_bilgisi(uxb,rt,motorlar=mot,program=goreli(p)),is_)
    ttk.Button(s3b, text='▶ Çalıştır', command=tek_baslat).pack(side='left', padx=12)

    # ---- Kaynak ve beklenti inceleme/düzenleme
    f4 = ttk.Frame(nb,padding=6); nb.add(f4,text='Test düzenleyici')
    edbar = ttk.Frame(f4); edbar.pack(fill='x')
    ed_path = tk.StringVar(); ttk.Entry(edbar,textvariable=ed_path,width=90,state='readonly').pack(side='left',fill='x',expand=True)
    ed_info = tk.StringVar(value='UTF-8 test kaynağı veya beklenti dosyası açın.'); ttk.Label(f4,textvariable=ed_info).pack(fill='x')
    edt = tk.Text(f4,wrap='none',undo=True,font=('Consolas',11)); edt.pack(fill='both',expand=True)
    ed = {'yol':None,'sha':None,'bom':False,'newline':'\n','text':'','kaynak':None}

    def ed_izin(p):
        p = Path(p).resolve()
        rel = p.relative_to(Path(REPO).resolve())
        if not rel.parts or rel.parts[0].lower() not in ('tests','xtestx'): raise ValueError('Düzenleme yalnız tests/ ve xtestx/ içinde yapılır.')
        if p.suffix.lower() not in {'.uxb','.bas','.txt','.json','.csv','.uxbh','.uxh'}: raise ValueError('Bu dosya türü düzenleyicide desteklenmiyor.')
        return p

    def ed_kirli(): return edt.get('1.0','end-1c') != ed['text']

    def editor_ac(yol):
        if not yol or not bos_mu(): return
        if ed_kirli() and not messagebox.askyesno('Kaydedilmedi','Kaydedilmemiş değişiklikleri bırakıp diğer dosyayı aç?'): return
        try:
            p=ed_izin(yol); raw=p.read_bytes() if p.exists() else b''
            metin=raw.decode('utf-8-sig').replace('\r\n','\n').replace('\r','\n')
            ed.update(yol=p,sha=sha(p),bom=raw.startswith(b'\xef\xbb\xbf'),newline='\r\n' if b'\r\n' in raw else '\n',text=metin)
            if p.suffix.lower() in TEST_UZANTILARI: ed['kaynak']=p
            ed_path.set(str(p)); edt.delete('1.0','end'); edt.insert('1.0',metin); edt.edit_reset()
            ed_info.set('Mevcut dosya' if p.exists() else 'Yeni dosya — henüz kaydedilmedi'); nb.select(f4)
        except (OSError,ValueError,UnicodeError) as e: messagebox.showerror('Dosya açılamadı',str(e))

    def ed_ac_dialog():
        editor_ac(filedialog.askopenfilename(initialdir=kl_v.get() if os.path.isdir(kl_v.get()) else REPO,filetypes=[('Test ve beklenti','*.uxb *.bas *.uxbh *.uxh *.txt *.json *.csv'),('Tümü','*.*')]))

    def ed_kaydet(farkli=False):
        if not bos_mu(): return
        if not ed['yol']: messagebox.showwarning('Dosya','Önce bir test açın.'); return
        try:
            p=ed['yol']; eski=ed['sha']
            if farkli:
                ad=filedialog.asksaveasfilename(initialdir=str(p.parent),initialfile=p.name,defaultextension=p.suffix)
                if not ad: return
                p=ed_izin(ad); eski=ed['sha'] if p==ed['yol'] else sha(p)
            p=ed_izin(p)
            if p.exists() and not messagebox.askyesno('Üzerine yaz',f'{goreli(p)} değiştirilsin mi?'): return
            veri=edt.get('1.0','end-1c'); dosya_kaydet(p,veri,eski,ed['bom'],ed['newline'])
            ed.update(yol=p,sha=sha(p),text=veri); ed_path.set(str(p)); ed_info.set('Kaydedildi: '+goreli(p))
            if p.suffix.lower() in TEST_UZANTILARI:
                ed['kaynak']=p
                if farkli: ed_info.set('Yeni test kaydedildi; beklenti dosyaları otomatik kopyalanmadı.')
        except (OSError,ValueError) as e: messagebox.showerror('Kaydetme başarısız',str(e))

    def ed_bek_ac(s):
        if ed['kaynak']: editor_ac(ed['kaynak'].parent/'expected'/(ed['kaynak'].stem+s))
        else: messagebox.showwarning('Beklenti','Önce bir .uxb/.bas test kaynağı açın.')

    def ed_tek():
        if ed_kirli(): messagebox.showwarning('Kaydedilmedi','Önce değişiklikleri kaydedin.'); return
        if ed['kaynak'] and ed['kaynak'].is_file(): pr_v.set(str(ed['kaynak'])); nb.select(f3)

    edalt=ttk.Frame(f4); edalt.pack(fill='x',pady=4)
    for text,cmd in [('Aç…',ed_ac_dialog),('Kaydet',ed_kaydet),('Farklı kaydet…',lambda:ed_kaydet(True)),('Kaynağa dön',lambda:editor_ac(ed['kaynak'])),('Beklenen çıktı',lambda:ed_bek_ac('.txt')),('İçerir',lambda:ed_bek_ac('.contains.txt')),('Çıkış kodu',lambda:ed_bek_ac('.rc.txt')),('Motor listesi',lambda:ed_bek_ac('.engines.txt')),('Tek programda aç',ed_tek)]:
        ttk.Button(edalt,text=text,command=cmd).pack(side='left',padx=2)

    # ---- Mevcut araçlar (elle, argümanlarla, komut onayıyla)
    f5=ttk.Frame(nb,padding=6); nb.add(f5,text='Araçlar')
    asol=ttk.Frame(f5); asol.pack(side='left',fill='both'); asag=ttk.Frame(f5); asag.pack(side='left',fill='both',expand=True,padx=6)
    arac_f= tk.StringVar(); ttk.Entry(asol,textvariable=arac_f,width=55).pack(fill='x')
    al= tk.Listbox(asol,width=58,exportselection=False); al.pack(fill='both',expand=True)
    argt=tk.Text(asag,height=6,wrap='none',font=('Consolas',10)); ttk.Label(asag,text='Argümanlar (her satır bir argüman; tırnak eklemeyin)').pack(anchor='w'); argt.pack(fill='x')
    alog=tk.Text(asag,wrap='none',font=('Consolas',10)); alog.pack(fill='both',expand=True)
    av=[]
    def arac_listele(_e=None):
        al.delete(0,'end')
        for p in av:
            if arac_f.get().casefold() in p.casefold(): al.insert('end',p)
    def arac_yenile(): av[:]=araclar(); arac_listele()
    arac_yenile(); arac_f.trace_add('write',lambda *_:arac_listele())
    ttk.Button(asol,text='Araç listesini yenile',command=arac_yenile).pack(fill='x')
    ttk.Label(asol,text='Gizli anahtarları argümanlara yazmayın;\nkomut ve çıktı yerel JSON geçmişine kaydedilir.',wraplength=310).pack(anchor='w')
    def arac_baslat():
        if not bos_mu(): return
        sec=al.curselection()
        if not sec: return
        ad=al.get(sec[0]); p=Path(REPO)/ad; args=[x for x in argt.get('1.0','end-1c').splitlines() if x!='']
        try: cmd=arac_komutu(p,args)
        except (ValueError,OSError) as e: messagebox.showerror('Araç',str(e)); return
        if not messagebox.askyesno('Araç çalıştırma',f'Bu araç proje dosyalarını değiştirebilir. Yetkili, güvenilir araç olduğundan emin olun.\n\n{cmd!r}\n\nÇalıştırılsın mı?'): return
        alog.delete('1.0','end'); ilerle.configure(maximum=1,value=0)
        uxb,rt=uxb_v.get(),rt_v.get(); ortam=dict(os.environ)
        if rt: ortam['UXB_NATIVE_RUNTIME_DIR']=rt
        def is_(kayit):
            r=komut_kos(cmd,ortam,lambda s:kuyruk.put(('araclog',s)),durdur)
            kayit.append(dict(r,ad=ad,betik_sha256=sha(p))); kuyruk.put(('araclog',f"\nSonuç: {r['durum']} rc={r['rc']} süre={r['sure_sn']} sn (programın anlamsal başarısı değil)."))
        baslat('arac',kosu_bilgisi(uxb,rt,arac=ad),is_)
    ttk.Button(asol,text='▶ Aracı çalıştır',command=arac_baslat).pack(fill='x')

    # ---- Kalıcı koşu geçmişi, önceki ve yeni koşu karşılaştırması
    f6=ttk.Frame(nb,padding=6); nb.add(f6,text='Geçmiş / farklar')
    gb=ttk.Frame(f6); gb.pack(fill='x'); once=tk.StringVar(); sonra=tk.StringVar()
    ttk.Label(gb,text='Önceki').grid(row=0,column=0,sticky='w'); ttk.Label(gb,text='Yeni').grid(row=1,column=0,sticky='w')
    c1=ttk.Combobox(gb,textvariable=once,width=76); c2=ttk.Combobox(gb,textvariable=sonra,width=76)
    c1.grid(row=0,column=1,sticky='ew'); c2.grid(row=1,column=1,sticky='ew'); gb.columnconfigure(1,weight=1)
    gt=tk.Text(f6,wrap='none',font=('Consolas',10)); gt.pack(fill='both',expand=True,pady=5)
    def gecmis_yenile():
        fs=[str(p) for p in sorted(gecmis_dizini().glob('*.json'),reverse=True)]
        c1.configure(values=fs); c2.configure(values=fs)
        if fs and not sonra.get(): sonra.set(fs[0])
        if len(fs)>1 and not once.get(): once.set(fs[1])
    def rapor_sec(v):
        p=filedialog.askopenfilename(initialdir=gecmis_dizini() if gecmis_dizini().is_dir() else REPO,filetypes=[('JSON','*.json')])
        if p: v.set(p)
    def fark_goster():
        try: s=karsilastir(rapor_oku(once.get()),rapor_oku(sonra.get()))
        except (OSError,ValueError,KeyError,TypeError) as e: messagebox.showerror('Karşılaştırma',str(e)); return
        gt.delete('1.0','end'); gt.insert('end',s)
    def rapor_goster(v):
        try: s=json.dumps(rapor_oku(v.get()),ensure_ascii=False,indent=2)
        except (OSError,ValueError,KeyError,TypeError) as e: messagebox.showerror('Rapor',str(e)); return
        gt.delete('1.0','end'); gt.insert('end',s)
    ttk.Button(gb,text='Aç…',command=lambda:rapor_sec(once)).grid(row=0,column=2); ttk.Button(gb,text='Aç…',command=lambda:rapor_sec(sonra)).grid(row=1,column=2)
    ttk.Button(gb,text='İncele',command=lambda:rapor_goster(once)).grid(row=0,column=3); ttk.Button(gb,text='İncele',command=lambda:rapor_goster(sonra)).grid(row=1,column=3)
    ttk.Button(gb,text='Farkları karşılaştır',command=fark_goster).grid(row=2,column=1,sticky='w',pady=4)
    ttk.Button(gb,text='Yenile',command=gecmis_yenile).grid(row=2,column=2); gecmis_yenile()

    def isle():
        try:
            while True:
                k = kuyruk.get_nowait()
                if k[0] == 'm':
                    sonuclar.append(k[1]); ilerle.configure(value=k[2])
                    durum_v.set('%d/%d  %s %s %s' % (k[2], k[3], k[1]['durum'], k[1]['motor'], k[1]['program']))
                    if k[2] % 25 == 0 or k[2] == k[3]: tabloyu_doldur()
                elif k[0] == 'mbitti':
                    tabloyu_doldur(); durum_v.set('Matris bitti — ' + oz_v.get())
                elif k[0] == 'log':
                    s = k[1]; etiket = 'g' if re.match(r'^\s*\[?(PASS|ONBELLEK)\b', s) else 'k' if re.match(r'^\s*\[?(FAIL|HATA|ZAMAN_ASIMI)\b', s) else ''
                    log.insert('end', s + '\n', etiket); log.see('end')
                elif k[0] == 'paket':
                    ad, r, i = k[1], k[2], k[3]
                    pt.insert('', 'end', values=[ad, r['toplam'], r['gecti'], r['kaldi'], r['sure_sn'],r['durum']],
                              tags=('kalan' if r['durum'] != 'BILDIRILDI' else '',))
                    ilerle.configure(value=i)
                elif k[0] == 'pbitti':
                    durum_v.set('Paketler bitti')
                elif k[0] == 'tek':
                    m, s, d = k[1], k[2], k[3]
                    tek_t.insert('end', '\n── %s %s (rc=%s, %ss)\n' % (m, d, s['rc'], s['sure_sn']), 'g' if d == 'GECTI' else 'k' if d == 'KALDI' else 'b')
                    tek_t.insert('end', s['cikti'] + '\n')
                    ilerle.configure(value=k[4])
                elif k[0] == 'tbitti':
                    durum_v.set('Program çalıştırma bitti')
                elif k[0] == 'araclog': alog.insert('end',k[1]+'\n'); alog.see('end')
                elif k[0] == 'bitis':
                    nonlocal mesgul, son_rapor
                    mesgul=False; tur,yol,hata,bilgi=k[1:]; son_rapor=yol
                    if tur=='matris': tabloyu_doldur(); son_bilgi.update(bilgi)
                    if yol: once.set(sonra.get()); sonra.set(str(yol)); gecmis_yenile()
                    durum_v.set(('HATA: '+hata if hata else 'İPTAL' if bilgi['iptal'] else 'Koşu tamamlandı; raporu inceleyin') + (' — '+str(yol) if yol else ''))
                    if hata: messagebox.showerror('Koşu',hata)
        except queue.Empty:
            pass
        kok.after(150, isle)
    def kapat():
        if mesgul:
            if messagebox.askyesno('Koşu sürüyor','Koşuyu durdur? Rapor yazıldıktan sonra pencereyi yeniden kapatın.'): durdur.set()
            return
        if ed_kirli() and not messagebox.askyesno('Kaydedilmedi','Test değişikliklerini kaydetmeden çıkılsın mı?'): return
        kok.destroy()
    kok.protocol('WM_DELETE_WINDOW',kapat)
    kok.after(150, isle)
    kok.mainloop()


if __name__ == '__main__':
    if len(sys.argv) > 1:
        sys.exit(cli(sys.argv[1:]))
    arayuz()
