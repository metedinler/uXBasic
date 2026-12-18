# Motor basina calisma suresi (derleme haric), en iyi N: python3 bench.py <comp_dir> <src.uxb> <ENG,...> [N]
import sys, os, time, tempfile, shutil, resource
sys.path.insert(0, os.path.dirname(__file__))
import uxb_wine_alti as alti
comp = alti.ROOT + '/build/compilers/' + sys.argv[1] + '/uxb.exe'; src = os.path.abspath(sys.argv[2]); n = int(sys.argv[4]) if len(sys.argv) > 4 else 3
w = alti.w
for eng in sys.argv[3].split(','):
    work = tempfile.mkdtemp(prefix='bench_', dir=alti.ROOT + '/build/claude_tmp')
    if eng in ('AST', 'MIR'):
        cmd = ['wine', w(comp), 'run', w(src)] + (['--interpreter-backend', 'MIR'] if eng == 'MIR' else []) + ['--out-root', w(work + '/build')]
    elif eng in ('x64', 'AST-x64'):
        rc, out, exe = alti.native_build(comp, src, work, ['--x64-mode', 'AST'] if eng == 'AST-x64' else [])
        cmd = ['wine', exe]
    elif eng == 'JS':
        alti.run(['wine', w(comp), 'jsw', w(src), '--js-out', w(work + '/program.js'), '--out-root', w(work + '/build')], work)
        cmd = ['node', work + '/program.js']
    else:
        alti.run(['wine', w(comp), 'wat', w(src), '--emit-wasm', '--wat-out', w(work + '/program.wat'), '--wasm-out', w(work + '/program.wasm'),
                  '--wat2wasm=' + w(alti.ROOT + '/tools/wabt/bin/wat2wasm.exe'), '--out-root', w(work + '/build')], work)
        cmd = ['node', work + '/run_wasm.js']
    best = 1e9; bcpu = 1e9; out = ''
    for _ in range(n):
        r0 = resource.getrusage(resource.RUSAGE_CHILDREN); t = time.perf_counter()
        rc, o, e = alti.run(cmd, work, timeout=900)
        wall = time.perf_counter() - t; r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
        cpu = (r1.ru_utime - r0.ru_utime) + (r1.ru_stime - r0.ru_stime)
        best = min(best, wall); bcpu = min(bcpu, cpu); out = alti.norm(o + e)[-40:]
    print(f'{sys.argv[1]:18s} {eng:8s} duvar {best:7.3f}s  cpu {bcpu:7.3f}s  {out}')
    shutil.rmtree(work, ignore_errors=True)
