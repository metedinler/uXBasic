# Yigin taramali ornekleyici: ana is parcacigi yigininda .text'e dusen adresleri sembollestirir (dahil-sayim, ornek basina bir kez).
import subprocess, re, sys, bisect, collections, os, time
exe, pid, tid, n, words = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]) if len(sys.argv) > 5 else 2048
env = {k: v for k, v in os.environ.items() if not k.startswith('MALLOC_') and k != 'TMPDIR'}; env.update(WINEPREFIX='/home/claude/.wine', WINEDEBUG='-all')
syms = []
for ln in subprocess.run(['x86_64-w64-mingw32-nm', '-C', exe], capture_output=True, text=True).stdout.splitlines():
    p = ln.split(None, 2)
    if len(p) == 3 and p[1] in 'tT' and not p[2].startswith('.'): syms.append((int(p[0], 16), p[2]))
syms.sort(); addrs = [a for a, _ in syms]
h = subprocess.run(['x86_64-w64-mingw32-objdump', '-h', exe], capture_output=True, text=True).stdout
m = re.search(r'\.text\s+([0-9a-f]+)\s+([0-9a-f]+)', h); size, lo = int(m.group(1), 16), int(m.group(2), 16); hi = lo + size
def name(a):
    i = bisect.bisect_right(addrs, a) - 1
    return syms[i][1] if i >= 0 else hex(a)
leaf = collections.Counter(); incl = collections.Counter(); ok = 0
for k in range(n):
    out = subprocess.run(['winedbg'], input=f'attach {pid}\nthread {tid}\ninfo regs\nx /{words}a $rsp\ndetach\nquit\n', capture_output=True, text=True, env=env, timeout=60).stdout
    rip = re.search(r'rip:([0-9a-f]+)', out)
    if not rip: continue
    ok += 1
    r = int(rip.group(1), 16)
    if lo <= r < hi: leaf[name(r)] += 1
    else: leaf['<dis:' + hex(r)[:8] + '>'] += 1
    seen = set()
    if lo <= r < hi: seen.add(name(r))
    for v in re.findall(r'\b([0-9a-f]{16})\b', out):
        a = int(v, 16)
        if lo <= a < hi: seen.add(name(a))
    for s in seen: incl[s] += 1
print(f'ornek={ok}')
print('LEAF:'); [print(f'{c:4d} {s}') for s, c in leaf.most_common(15)]
print('DAHIL (yigin taramasi):'); [print(f'{c:4d} {s}') for s, c in incl.most_common(45)]
