#!/usr/bin/env python3
"""uXBasic motor kosucusu (Wine). Kullanim: kos.py <derleyici_klasoru> <test_klasoru> [motorlar]"""
import subprocess, sys, os, json, shutil, hashlib
PFX='/home/claude/.wine'; ROOT=PFX+'/drive_c/uxb'
ENV={k:v for k,v in os.environ.items() if not k.startswith('MALLOC_') and k!='TMPDIR'}; ENV.update(WINEDEBUG='-all', WINEPREFIX=PFX)
def w(p): return 'C:\\uxb\\'+p.replace('/','\\')
def run(args, t=120):
    try:
        r=subprocess.run(args,cwd=ROOT,env=ENV,capture_output=True,timeout=t)
        return r.returncode,(r.stdout+r.stderr).decode('utf-8','replace').replace('\r','')
    except subprocess.TimeoutExpired: return -9,'TIMEOUT'
def clean(o): return '\n'.join(l for l in o.split('\n') if l.strip() and not l.startswith(('INFO','WARN')))
def engine(comp, src, eng, out):
    exe=['wine', w(f'build/compilers/{comp}/uxb.exe')]
    shutil.rmtree(ROOT+'/'+out, ignore_errors=True); os.makedirs(ROOT+'/'+out)
    if eng=='AST': rc,o=run(exe+['run',w(src),'--out-root',w(out)])
    elif eng=='MIR': rc,o=run(exe+['run',w(src),'--out-root',w(out),'--interpreter-backend','MIR'])
    elif eng=='JS':
        rc,o=run(exe+['jsw',w(src),'--out-root',w(out),'--js-out',w(out+'/program.js')])
        if rc==0 and os.path.exists(ROOT+'/'+out+'/program.js'): rc,o=run(['node',ROOT+'/'+out+'/program.js'])
        else: o='BUILDFAIL '+clean(o)
    return rc,clean(o)
if __name__=='__main__':
    comp,tdir=sys.argv[1],sys.argv[2]; engs=(sys.argv[3] if len(sys.argv)>3 else 'AST,MIR,JS').split(',')
    res=[]; ok=tot=0
    for f in sorted(os.listdir(ROOT+'/'+tdir)):
        if not f.endswith('.uxb'): continue
        n=f[:-4]; ep=f'{ROOT}/{tdir}/expected/{n}.txt'
        exp=open(ep,encoding='utf-8').read().replace('\r','').strip() if os.path.exists(ep) else None
        for e in engs:
            rc,o=engine(comp,f'{tdir}/{f}',e,f'build/kos/{comp}/{n}/{e}')
            p = exp is not None and o.strip()==exp
            tot+=1; ok+=p
            res.append(dict(test=n,engine=e,rc=rc,passed=p,actual=o,expected=exp))
            print(('PASS' if p else 'FAIL'), n, e, '' if p else '-> '+o.replace('\n',' | ')[:160])
    print(f'TOPLAM {ok}/{tot}  derleyici={comp}')
    json.dump(res,open(f'{ROOT}/build/kos/{comp}/{os.path.basename(tdir)}.json','w'),ensure_ascii=False,indent=1)
