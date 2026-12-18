# Fark testi: iki derleyicinin ayni kaynaklarda (motor basina) cikti+rc karsilastirmasi. Beklenen dosya gerekmez.
import sys, os, glob, json, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(__file__))
import uxb_wine_alti as alti
a, b, td, engines = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(',')
jobs = int(sys.argv[5]) if len(sys.argv) > 5 else 2
srcs = sorted(glob.glob(os.path.join(alti.ROOT, td, '*.uxb')))
def one(comp, src, eng):
    r = alti.run_case(alti.ROOT + '/build/compilers/' + comp + '/uxb.exe', os.path.dirname(src), os.path.basename(src)[:-4], {'kv': True, 'contains': {}, 'rc': {}, 'output': ''}, eng)
    return r['actual']
work = [(s, e) for s in srcs for e in engines]
diff = 0
with cf.ThreadPoolExecutor(jobs) as ex:
    fa = {w: ex.submit(one, a, *w) for w in work}; fb = {w: ex.submit(one, b, *w) for w in work}
    for w in work:
        x, y = fa[w].result(), fb[w].result()
        if x != y:
            diff += 1; print(f'FARK {os.path.basename(w[0])} {w[1]}\n  A: {x[:300]!r}\n  B: {y[:300]!r}')
print(f'toplam={len(work)} fark={diff}')
