#!/usr/bin/env python3
"""Ret (reddetme) kosucusu: cases.json'daki her vaka icin beklenen mesaj + kaynak satir/sutun kontrolu.
Kullanim: ret_kos.py <derleyici> <ret_klasoru> [AST,MIR,JS]"""
import sys, os, json, glob, shutil
sys.path.insert(0, os.path.dirname(__file__)); import uxb_wine_kos as kos
comp, rdir = sys.argv[1], sys.argv[2]; engs=(sys.argv[3] if len(sys.argv)>3 else 'AST,MIR,JS').split(',')
cases=json.load(open(f'{kos.ROOT}/{rdir}/cases.json'))['cases']; ok=tot=0; rows=[]
for n,msg in sorted(cases.items()):
    for e in engs:
        out=f'build/claude_reports/ret/{comp}/{n}_{e}'
        shutil.rmtree(kos.ROOT+'/'+out, ignore_errors=True); os.makedirs(kos.ROOT+'/'+out)
        exe=['wine', kos.w(f'build/compilers/{comp}/uxb.exe')]; src=kos.w(f'{rdir}/{n}.uxb')
        a={'AST':['run',src],'MIR':['run',src,'--interpreter-backend','MIR'],'JS':['jsw',src,'--js-out',kos.w(out+'/p.js')]}[e]
        rc,o=kos.run(exe+a+['--out-root',kos.w(out)])
        f=glob.glob(f'{kos.ROOT}/{out}/*/json/diagnostics/all_diagnostics.json')
        d=json.load(open(f[0]))['diagnostics'][0] if f else {}
        s=d.get('source',{}); m=d.get('message_en','')
        good = msg in m and s.get('known') and s.get('line',0)>0 and s.get('col',0)>0
        tot+=1; ok+=bool(good); rows.append((n,e,'PASS' if good else 'FAIL',s.get('line'),s.get('col'),m[:70]))
for r in rows: print('%-16s %-4s %-4s L%s C%s  %s'%r)
print(f'{ok}/{tot}')
