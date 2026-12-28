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

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
MOTORLAR = ['AST', 'MIR', 'x64', 'AST-x64', 'JS', 'WASM']
URUN_MOTORLARI = ['MIR', 'x64', 'JS', 'WASM']
DONMUS = {'AST', 'AST-x64'}           # S-803: dondurulmuş, geliştirilmiyor (emekli değil)
SURE = 300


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
    p = os.path.join(REPO, 'build', 'runtime', 'claude_s788')
    return p if os.path.isdir(p) else ''


def node_yolu():
    return shutil.which('node') or ''


def wat2wasm_yolu():
    p = os.path.join(REPO, 'tools', 'wabt', 'bin', 'wat2wasm.exe')
    return p if os.path.isfile(p) else ''


# ------------------------------------------------------------------ çalıştırma
def kos(arglist, cwd, ortam, sure=SURE):
    """(çıktı, çıkış kodu, zaman aşımı mı)"""
    try:
        r = subprocess.run(arglist, cwd=cwd, env=ortam, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=sure,
                           creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        return r.stdout.decode('utf-8', errors='replace'), r.returncode, False
    except subprocess.TimeoutExpired as e:
        return (e.stdout or b'').decode('utf-8', errors='replace'), -1, True
    except OSError as e:
        return 'BASLATILAMADI: %s' % e, -2, False


def norm(s, ham=False):
    s = s.replace('\r', '')
    sat = [l for l in s.split('\n') if l.strip() and (ham or not re.match(r'^(INFO|WARN)', l))]
    return '\n'.join(sat)


def motor_calistir(motor, prog, uxb, runtime='', sure=SURE):
    """Bir programı bir motorda çalıştırır. Dönen: dict(cikti, rc, sure_sn)."""
    t0 = time.time()
    ortam = dict(os.environ)
    if runtime: ortam['UXB_NATIVE_RUNTIME_DIR'] = runtime
    work = tempfile.mkdtemp(prefix='uxbta_')
    rc = None; za = False
    try:
        prog = os.path.abspath(prog)
        if motor == 'AST':
            o, rc, za = kos([uxb, 'run', prog], work, ortam, sure); out = norm(o)
        elif motor == 'MIR':
            o, rc, za = kos([uxb, 'run', prog, '--interpreter-backend', 'MIR'], work, ortam, sure); out = norm(o)
        elif motor in ('x64', 'AST-x64'):
            ek = ['--x64-mode', 'AST'] if motor == 'AST-x64' else []
            o, rc, za = kos([uxb, 'bld', prog] + ek + ['-o', 'out_%s.exe' % motor], work, ortam, sure)
            m = re.search(r'build tamamlandi: (\S+)', o)
            if m:
                exe = m.group(1).strip()
                if not os.path.isabs(exe): exe = os.path.join(work, exe)
                o, rc, za = kos([exe], work, ortam, sure); out = norm(o)
            else:
                out = 'BUILDFAIL: ' + norm(o, True)
        elif motor == 'JS':
            node = node_yolu()
            if not node: return {'cikti': 'BUILDFAIL: node bulunamadi', 'rc': None, 'sure_sn': 0.0}
            js = os.path.join(work, 'p.js')
            o, rc, za = kos([uxb, 'jsw', prog, '--js-out', js], work, ortam, sure)
            if os.path.isfile(js):
                o, rc, za = kos([node, js], work, ortam, sure); out = norm(o)
            else:
                out = 'BUILDFAIL: ' + norm(o)
        elif motor == 'WASM':
            node, w2w = node_yolu(), wat2wasm_yolu()
            if not node or not w2w: return {'cikti': 'BUILDFAIL: node ya da wat2wasm bulunamadi', 'rc': None, 'sure_sn': 0.0}
            wd = os.path.join(work, 'wasm'); os.makedirs(wd, exist_ok=True)
            o, rc, za = kos([uxb, 'wat', prog, '--emit-wasm', '--wasm-out', os.path.join(wd, 'p.wasm'),
                             '--wat-out', os.path.join(wd, 'p.wat'), '--wat2wasm=' + w2w], work, ortam, sure)
            if os.path.isfile(os.path.join(wd, 'p.wasm')):
                o, rc, za = kos([node, os.path.join(wd, 'run_wasm.js')], work, ortam, sure); out = norm(o)
            else:
                out = 'BUILDFAIL: ' + norm(o)
        else:
            return {'cikti': 'bilinmeyen motor %s' % motor, 'rc': None, 'sure_sn': 0.0}
        if za: out = 'ZAMAN-ASIMI\n' + out
        return {'cikti': out, 'rc': rc, 'sure_sn': round(time.time() - t0, 2)}
    finally:
        shutil.rmtree(work, ignore_errors=True)


def harita(yol):
    h = {}
    if os.path.isfile(yol):
        for ln in open(yol, encoding='utf-8-sig', errors='replace'):
            m = re.match(r'^\s*([^=]+)=(.*)$', ln.rstrip('\r\n'))
            if m: h[m.group(1).strip()] = m.group(2)
    return h


def beklenti(prog):
    kok = os.path.dirname(prog); ad = os.path.splitext(os.path.basename(prog))[0]
    e = os.path.join(kok, 'expected')
    ef = os.path.join(e, ad + '.engines.txt')
    motorlar = open(ef, encoding='utf-8-sig').read().split() if os.path.isfile(ef) else list(MOTORLAR)
    xf = os.path.join(e, ad + '.txt')
    birebir = open(xf, encoding='utf-8-sig').read().strip().replace('\r', '') if os.path.isfile(xf) else ''
    icerir = harita(os.path.join(e, ad + '.contains.txt'))
    if 'ALL' in icerir:
        for m in motorlar: icerir.setdefault(m, icerir['ALL'])
    return {'motorlar': motorlar, 'birebir': birebir, 'icerir': icerir, 'rc': harita(os.path.join(e, ad + '.rc.txt')),
            'var': os.path.isfile(xf) or bool(icerir)}


def degerlendir(motor, sonuc, bek):
    out = sonuc['cikti']
    if motor in bek['icerir']:
        ok = bek['icerir'][motor] in out; ne = 'içerir: ' + bek['icerir'][motor]
    else:
        ok = out == bek['birebir']; ne = bek['birebir']
    if ok and motor in bek['rc'] and str(sonuc['rc']) != bek['rc'][motor].strip():
        ok = False; ne += '  (çıkış kodu %s beklendi)' % bek['rc'][motor].strip()
    return ok, ne


def klasor_programlari(klasor, filtre=''):
    p = sorted(glob.glob(os.path.join(klasor, '*.uxb')))
    if filtre: p = [x for x in p if filtre.lower() in os.path.basename(x).lower()]
    return p


def matris_kos(klasor, motorlar, uxb, runtime, paralel=4, filtre='', geri=None, durdur=None):
    """Döner: liste[dict(program, motor, durum, beklenen, cikti, rc, sure_sn)]. durum: GECTI/KALDI/YOK."""
    isler = []
    for prog in klasor_programlari(klasor, filtre):
        bek = beklenti(prog)
        for m in motorlar:
            isler.append((prog, m, bek))
    sonuc = []

    def tek(is_):
        prog, m, bek = is_
        if durdur is not None and durdur.is_set():
            return None
        ad = os.path.splitext(os.path.basename(prog))[0]
        if m not in bek['motorlar']:
            return {'program': ad, 'yol': prog, 'motor': m, 'durum': 'YOK', 'beklenen': '(bu motor için beklenti yok)', 'cikti': '', 'rc': None, 'sure_sn': 0}
        s = motor_calistir(m, prog, uxb, runtime)
        ok, ne = degerlendir(m, s, bek)
        return {'program': ad, 'yol': prog, 'motor': m, 'durum': 'GECTI' if ok else 'KALDI', 'beklenen': ne,
                'cikti': s['cikti'], 'rc': s['rc'], 'sure_sn': s['sure_sn']}

    with cf.ThreadPoolExecutor(max_workers=max(1, paralel)) as ex:
        for r in ex.map(tek, isler):
            if r is None: continue
            sonuc.append(r)
            if geri: geri(r, len(sonuc), len(isler))
    return sonuc


def ozet(sonuc):
    o = {}
    for m in MOTORLAR:
        for r in sonuc:
            if r['motor'] == m:
                d = o.setdefault(m, {'GECTI': 0, 'KALDI': 0, 'YOK': 0}); d[r['durum']] += 1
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
        bul.append((os.path.basename(os.path.dirname(p)), p, []))
    kv = os.path.join(REPO, 'tests', 'kv_kapanis', 'run_kv_kapanis_tests.ps1')
    if os.path.isfile(kv):
        for k in ('anahtar_kapsam',):
            if os.path.isdir(os.path.join(REPO, 'tests', k)):
                bul.append((k, kv, ['-Kok', os.path.join('tests', k)]))
    return bul


def paket_kos(betik, ek, uxb, runtime, satir=None, paralel=0, durdur=None):
    ortam = dict(os.environ)
    if runtime: ortam['UXB_NATIVE_RUNTIME_DIR'] = runtime
    arg = ['pwsh', '-NoProfile', '-File', betik, '-Uxb', uxb] + ek
    if paralel and os.path.basename(betik) == 'run_kv_kapanis_tests.ps1': arg += ['-Paralel', str(paralel)]
    t0 = time.time(); topla = []
    p = subprocess.Popen(arg, cwd=REPO, env=ortam, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    for b in iter(p.stdout.readline, b''):
        s = b.decode('utf-8', errors='replace').rstrip('\r\n')
        topla.append(s)
        if satir: satir(s)
        if durdur is not None and durdur.is_set():
            p.kill(); break
    p.wait()
    metin = '\n'.join(topla)
    m = re.findall(r'Toplam:\s*(\d+)\s+PASS:\s*(\d+)\s+FAIL:\s*(\d+)', metin)
    if m:
        tp, pa, fa = map(int, m[-1])
    else:
        m = re.findall(r'SONUC:\s*(\d+)\s+gecti,\s*(\d+)\s+kaldi', metin)
        if m:
            pa, fa = map(int, m[-1]); tp = pa + fa
        else:
            # uxb_test.ps1 paket satırları "[PASS]" / "[FAIL]" / "[ZAMAN_ASIMI]" / "[ONBELLEK]" biçimindedir
            pa = len(re.findall(r'^\s*\[?(PASS|ONBELLEK)\b', metin, re.M))
            fa = len(re.findall(r'^\s*\[?(FAIL|ZAMAN_ASIMI)\b', metin, re.M)); tp = pa + fa
    return {'rc': p.returncode, 'toplam': tp, 'gecti': pa, 'kaldi': fa, 'sure_sn': round(time.time() - t0, 1)}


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
    renk = {'GECTI': '#1b7f3b', 'KALDI': '#b3261e', 'YOK': '#8a8a8a'}
    isaret = {'GECTI': '✓', 'KALDI': '✗', 'YOK': '—'}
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
        for ad in a.adlar:
            if ad not in bil: print('HATA: paket yok: %s (liste için: paketler)' % ad); return 2
        for ad in a.adlar:
            b, ek = bil[ad]; print('=== %s' % ad)
            r = paket_kos(b, ek, uxb, runtime, satir=print, paralel=a.paralel)
            print('=== %s: toplam %s, geçti %s, kaldı %s, %ss (rc=%s)' % (ad, r['toplam'], r['gecti'], r['kaldi'], r['sure_sn'], r['rc']))
            if r['kaldi'] or r['rc'] not in (0, None): kotu += 1
        return 1 if kotu else 0
    motorlar = [m.strip() for m in a.motorlar.split(',') if m.strip()]
    yanlis = [m for m in motorlar if m not in MOTORLAR]
    if yanlis: print('HATA: bilinmeyen motor: %s (geçerli: %s)' % (', '.join(yanlis), ', '.join(MOTORLAR))); return 2
    if a.komut == 'program':
        if not os.path.isfile(a.dosya): print('HATA: program yok: %s' % a.dosya); return 2
        bek = beklenti(os.path.abspath(a.dosya)); kotu = 0
        for m in motorlar:
            s = motor_calistir(m, a.dosya, uxb, runtime)
            durum = ''
            if bek['var'] and m in bek['motorlar']:
                ok, _ = degerlendir(m, s, bek); durum = 'GECTI' if ok else 'KALDI'; kotu += 0 if ok else 1
            print('--- %s %s (rc=%s, %ss)\n%s' % (m, durum, s['rc'], s['sure_sn'], s['cikti']))
        return 1 if kotu else 0
    klasor = os.path.abspath(a.klasor)
    if not klasor_programlari(klasor, a.filtre): print('HATA: klasörde .uxb yok: %s' % klasor); return 2

    def geri(r, i, n):
        if not a.sessiz or r['durum'] == 'KALDI':
            print('[%d/%d] %-6s %-8s %s' % (i, n, r['durum'], r['motor'], r['program']))
            if r['durum'] == 'KALDI':
                print('        beklenen: %s\n        gelen   : %s' % (r['beklenen'].replace('\n', ' | ')[:300], r['cikti'].replace('\n', ' | ')[:300]))
    sonuc = matris_kos(klasor, motorlar, uxb, runtime, a.paralel, a.filtre, geri)
    print('==================== ÖZET ====================')
    for m, d in ozet(sonuc).items():
        print('%-8s geçti %4d  kaldı %4d  beklenti yok %4d%s' % (m, d['GECTI'], d['KALDI'], d['YOK'], '  (dondurulmuş)' if m in DONMUS else ''))
    bilgi = {'derleyici': os.path.relpath(uxb, REPO), 'klasor': os.path.relpath(klasor, REPO), 'tarih': time.strftime('%Y-%m-%d %H:%M')}
    if a.json: kaydet_json(sonuc, a.json, bilgi); print('JSON:', a.json)
    if a.csv: kaydet_csv(sonuc, a.csv); print('CSV:', a.csv)
    if a.html: kaydet_html(sonuc, a.html, bilgi); print('HTML:', a.html)
    return 1 if any(r['durum'] == 'KALDI' for r in sonuc) else 0


# ------------------------------------------------------------------ görsel arayüz
def arayuz():
    import queue, tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    kok = tk.Tk(); kok.title('uXBasic test arayüzü'); kok.geometry('1280x820')
    kuyruk = queue.Queue(); durdur = threading.Event()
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

    # ---- Motor matrisi
    f1 = ttk.Frame(nb, padding=6); nb.add(f1, text='Motor matrisi')
    s1 = ttk.Frame(f1); s1.pack(fill='x')
    ttk.Label(s1, text='Test klasörü:').pack(side='left')
    kl_v = tk.StringVar(value=os.path.join(REPO, 'tests', 'anahtar_kapsam'))
    ttk.Entry(s1, textvariable=kl_v, width=60).pack(side='left', padx=4)
    ttk.Button(s1, text='Seç…', command=lambda: kl_v.set(filedialog.askdirectory(initialdir=os.path.join(REPO, 'tests')) or kl_v.get())).pack(side='left')
    ttk.Label(s1, text='  Ad süzgeci:').pack(side='left'); fl_v = tk.StringVar(); ttk.Entry(s1, textvariable=fl_v, width=18).pack(side='left')
    ttk.Label(s1, text='  Paralel:').pack(side='left'); par_v = tk.IntVar(value=4); ttk.Spinbox(s1, from_=1, to=16, textvariable=par_v, width=4).pack(side='left')
    s1b = ttk.Frame(f1); s1b.pack(fill='x', pady=4)
    mot_v = {m: tk.BooleanVar(value=(m in URUN_MOTORLARI)) for m in MOTORLAR}
    ttk.Label(s1b, text='Motorlar:').pack(side='left')
    for m in MOTORLAR:
        ttk.Checkbutton(s1b, text=m + (' (donmuş)' if m in DONMUS else ''), variable=mot_v[m]).pack(side='left', padx=3)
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
        isaret = {'GECTI': '✓ geçti', 'KALDI': '✗ KALDI', 'YOK': '—'}
        for p in sorted(hucre):
            d = hucre[p]; kalan = any(r['durum'] == 'KALDI' for r in d.values())
            if yalniz_kalan.get() and not kalan: continue
            tablo.insert('', 'end', iid=p, values=[p] + [isaret[d[m]['durum']] if m in d else '' for m in MOTORLAR],
                         tags=('kalan' if kalan else 'tam',))
        oz_v.set('   '.join('%s: %d/%d geçti' % (m, d['GECTI'], d['GECTI'] + d['KALDI']) for m, d in ozet(sonuclar).items()))

    ttk.Checkbutton(s1b, text='Yalnız kalanları göster', variable=yalniz_kalan, command=tabloyu_doldur).pack(side='left', padx=12)
    ttk.Label(f1, textvariable=oz_v, font=('Segoe UI', 10, 'bold')).pack(fill='x')

    def ayrinti(_e=None):
        sec = tablo.selection()
        if not sec: return
        p = sec[0]; ayr.delete('1.0', 'end')
        satirlar = [r for r in sonuclar if r['program'] == p]
        if satirlar:
            try:
                ayr.insert('end', 'KAYNAK  %s\n' % satirlar[0]['yol'], 'b')
                ayr.insert('end', open(satirlar[0]['yol'], encoding='utf-8-sig').read() + '\n')
            except OSError:
                pass
        for r in sorted(satirlar, key=lambda r: MOTORLAR.index(r['motor'])):
            ayr.insert('end', '\n── %s: %s  (rc=%s, %ss)\n' % (r['motor'], r['durum'], r['rc'], r['sure_sn']),
                       'g' if r['durum'] == 'GECTI' else 'k' if r['durum'] == 'KALDI' else 'b')
            ayr.insert('end', 'beklenen: %s\n' % r['beklenen'].replace('\n', ' | '))
            ayr.insert('end', 'gelen   : %s\n' % r['cikti'].replace('\n', ' | '))
    tablo.bind('<<TreeviewSelect>>', ayrinti)

    def matris_baslat():
        mot = [m for m in MOTORLAR if mot_v[m].get()]
        if not mot: messagebox.showwarning('Motor', 'En az bir motor seçin.'); return
        kl = kl_v.get(); progs = klasor_programlari(kl, fl_v.get())
        if not progs: messagebox.showwarning('Klasör', 'Bu klasörde .uxb yok.'); return
        durdur.clear(); sonuclar.clear(); tabloyu_doldur()
        ilerle.configure(maximum=len(progs) * len(mot), value=0)
        uxb, rt, par, fl = uxb_v.get(), rt_v.get(), par_v.get(), fl_v.get()

        def is_():
            matris_kos(kl, mot, uxb, rt, par, fl, lambda r, i, n: kuyruk.put(('m', r, i, n)), durdur)
            kuyruk.put(('mbitti',))
        threading.Thread(target=is_, daemon=True).start()

    def kaydet():
        if not sonuclar: return
        yol = filedialog.asksaveasfilename(defaultextension='.html', filetypes=[('HTML', '*.html'), ('JSON', '*.json'), ('CSV', '*.csv')],
                                           initialfile='motor_matrisi_%s' % time.strftime('%Y%m%d_%H%M'))
        if not yol: return
        bilgi = {'derleyici': os.path.basename(uxb_v.get()), 'klasor': kl_v.get(), 'tarih': time.strftime('%Y-%m-%d %H:%M')}
        if yol.lower().endswith('.json'): kaydet_json(sonuclar, yol, bilgi)
        elif yol.lower().endswith('.csv'): kaydet_csv(sonuclar, yol)
        else: kaydet_html(sonuclar, yol, bilgi)
        durum_v.set('Kaydedildi: ' + yol)
    s1c = ttk.Frame(f1); s1c.pack(fill='x', pady=4)
    ttk.Button(s1c, text='▶ Matrisi koş', command=matris_baslat).pack(side='left')
    ttk.Button(s1c, text='Rapor kaydet (HTML/JSON/CSV)…', command=kaydet).pack(side='left', padx=6)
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
    pt = ttk.Treeview(sag, columns=['paket', 'toplam', 'gecti', 'kaldi', 'sure'], show='headings', height=8)
    for c, t, w in [('paket', 'Paket', 260), ('toplam', 'Toplam', 80), ('gecti', 'Geçti', 80), ('kaldi', 'Kaldı', 80), ('sure', 'Süre (sn)', 90)]:
        pt.heading(c, text=t); pt.column(c, width=w, anchor='w' if c == 'paket' else 'e')
    pt.tag_configure('kalan', background='#fde8e6'); pt.tag_configure('tam', background='#e8f5ec')
    pt.pack(fill='x')
    log = tk.Text(sag, wrap='none', font=('Consolas', 9)); log.pack(fill='both', expand=True, pady=4)
    log.tag_configure('g', foreground='#1b7f3b'); log.tag_configure('k', foreground='#b3261e')

    def paket_baslat():
        sec = [pk_liste[i] for i in pl.curselection()]
        if not sec: messagebox.showwarning('Paket', 'Paket seçin.'); return
        durdur.clear(); log.delete('1.0', 'end'); ilerle.configure(maximum=len(sec), value=0)
        uxb, rt, par = uxb_v.get(), rt_v.get(), kpar_v.get()

        def is_():
            for i, (ad, b, ek) in enumerate(sec):
                if durdur.is_set(): break
                kuyruk.put(('log', '===== %s' % ad))
                r = paket_kos(b, ek, uxb, rt, lambda s: kuyruk.put(('log', s)), par, durdur)
                kuyruk.put(('paket', ad, r, i + 1))
            kuyruk.put(('pbitti',))
        threading.Thread(target=is_, daemon=True).start()
    ttk.Button(sol, text='▶ Seçilenleri koş', command=paket_baslat).pack(fill='x', pady=6)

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
        p = pr_v.get()
        if not os.path.isfile(p): messagebox.showwarning('Program', 'Program dosyası seçin.'); return
        tek_t.delete('1.0', 'end'); tek_t.insert('end', open(p, encoding='utf-8-sig', errors='replace').read() + '\n', 'b')
        mot = [m for m in MOTORLAR if tmot_v[m].get()]; bek = beklenti(os.path.abspath(p)); uxb, rt = uxb_v.get(), rt_v.get()

        def is_():
            for m in mot:
                s = motor_calistir(m, p, uxb, rt)
                d = ''
                if bek['var'] and m in bek['motorlar']:
                    d = 'GECTI' if degerlendir(m, s, bek)[0] else 'KALDI'
                kuyruk.put(('tek', m, s, d))
            kuyruk.put(('tbitti',))
        threading.Thread(target=is_, daemon=True).start()
    ttk.Button(s3b, text='▶ Çalıştır', command=tek_baslat).pack(side='left', padx=12)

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
                    pt.insert('', 'end', values=[ad, r['toplam'], r['gecti'], r['kaldi'], r['sure_sn']],
                              tags=('kalan' if (r['kaldi'] or r['rc']) else 'tam',))
                    ilerle.configure(value=i)
                elif k[0] == 'pbitti':
                    durum_v.set('Paketler bitti')
                elif k[0] == 'tek':
                    m, s, d = k[1], k[2], k[3]
                    tek_t.insert('end', '\n── %s %s (rc=%s, %ss)\n' % (m, d, s['rc'], s['sure_sn']), 'g' if d == 'GECTI' else 'k' if d == 'KALDI' else 'b')
                    tek_t.insert('end', s['cikti'] + '\n')
                elif k[0] == 'tbitti':
                    durum_v.set('Program çalıştırma bitti')
        except queue.Empty:
            pass
        kok.after(150, isle)
    kok.after(150, isle)
    kok.mainloop()


if __name__ == '__main__':
    if len(sys.argv) > 1:
        sys.exit(cli(sys.argv[1:]))
    arayuz()
