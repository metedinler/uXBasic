#!/usr/bin/env python3
from __future__ import annotations
import argparse,csv,json,subprocess,time
from pathlib import Path

STEP_CMDS={
 'PAR': lambda e,s,o: (f'"{e}" "{s}" --ast-json-out "{o}/ast.json" --parser-diagnostics-json-out "{o}/parser_diag.json"',[f'{o}/ast.json',f'{o}/parser_diag.json']),
 'AST': lambda e,s,o: (f'"{e}" "{s}" --ast-contract-check --ast-json-out "{o}/ast.json" --ast-contract-json-out "{o}/ast_contract.json"',[f'{o}/ast.json',f'{o}/ast_contract.json']),
 'SEM': lambda e,s,o: (f'"{e}" "{s}" --semantic --symbol-table-json-out "{o}/symbol.json" --type-table-json-out "{o}/type.json" --layout-report-json-out "{o}/layout.json" --hir-inventory-json-out "{o}/hir.json" --semantic-diagnostics-json-out "{o}/sem_diag.json"',[f'{o}/symbol.json',f'{o}/type.json',f'{o}/layout.json',f'{o}/hir.json',f'{o}/sem_diag.json']),
 'INTERP_AST': lambda e,s,o: (f'"{e}" "{s}" --execmem --interpreter-backend AST --console-mode CAPTURE --program-output-out "{o}/stdout.txt" --program-output-json-out "{o}/out.json" --artifact-report-json-out "{o}/run.json"',[f'{o}/stdout.txt',f'{o}/out.json',f'{o}/run.json']),
 'NEG_NATIVE_JS': lambda e,s,o: (f'"{e}" "{s}" --semantic --emit-js --js-out "{o}/program.js" --backend-report-json-out "{o}/js_report.json"',[f'{o}/js_report.json']),
 'NEG_NATIVE_WASM': lambda e,s,o: (f'"{e}" "{s}" --semantic --emit-wat --wat-out "{o}/program.wat" --backend-report-json-out "{o}/wasm_report.json"',[f'{o}/wasm_report.json']),
}
PLACE=['GENERATED_PLACEHOLDER','uxb-placeholder-artifact-1','placeholder artifact']

def rr(p:Path,r:Path):
  try:return str(p.relative_to(r)).replace('\\','/')
  except:return str(p).replace('\\','/')

def run(cmd,cwd,log):
  pr=subprocess.run(cmd,cwd=str(cwd),shell=True,capture_output=True,text=True,errors='replace')
  log.parent.mkdir(parents=True,exist_ok=True)
  log.write_text((pr.stdout or '')+'\n'+(pr.stderr or ''),encoding='utf-8')
  return pr.returncode

def bad_placeholder(p:Path):
  if not p.exists() or p.stat().st_size==0:return True
  t=p.read_text(encoding='utf-8',errors='ignore')[:4096]
  return any(m in t for m in PLACE)

def main():
  ap=argparse.ArgumentParser()
  ap.add_argument('--root',default='.')
  ap.add_argument('--plan',default='tests/adim32b_strict/expected/adim32b_strict_plan.csv')
  ap.add_argument('--out',default='reports/control/current/adim32b_strict')
  ap.add_argument('--exe',default='compiler/wrappers/uxb_main_wrapper_64.exe')
  a=ap.parse_args()
  root=Path(a.root).resolve()
  rows=list(csv.DictReader((root/a.plan).open('r',encoding='utf-8-sig')))
  out=root/a.out; out.mkdir(parents=True,exist_ok=True)
  res=[]; fail=0; miss=0
  for i,row in enumerate(rows,1):
    tid=row['test_id']; step=row['step'].upper(); src=root/row['source']
    polarity=(row.get('polarity','') or '').strip().lower()
    step_out=out/tid/step; step_out.mkdir(parents=True,exist_ok=True)
    cmd,outs=STEP_CMDS[step](str(root/a.exe),rr(src,root),rr(step_out,root))
    log=step_out/'run.log'; t0=time.time(); rc=run(cmd,root,log); dur=round(time.time()-t0,3)
    exp=int(row['expected_exit'])
    if polarity=='negative' and exp!=0:
      ok=(rc!=0)
    else:
      ok=(rc==exp)
    missing=[]
    for op in outs:
      p=root/op
      if exp==0 and (not p.exists() or p.stat().st_size==0): missing.append(op)
      if exp==0 and p.exists() and bad_placeholder(p): missing.append(op)
    if missing: ok=False; miss += len(missing)
    if (step=='NEG_NATIVE_JS' or step=='NEG_NATIVE_WASM') and exp!=0:
      txt=log.read_text(encoding='utf-8',errors='ignore').lower()
      if ('native' not in txt and 'dll' not in txt and 'api' not in txt): ok=False
    if not ok: fail+=1
    res.append({'test_id':tid,'step':step,'expected_exit':exp,'actual_exit':rc,'result':'PASS' if ok else 'FAIL','missing_outputs':'|'.join(missing),'log_file':rr(log,root),'duration_sec':dur,'note':row.get('note','')})
  csvp=root/'reports/control/current/adim32b_strict_results.csv'
  with csvp.open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['test_id','step','expected_exit','actual_exit','result','missing_outputs','log_file','duration_sec','note'])
    w.writeheader(); w.writerows(res)
  gate={'schema':'uxb-adim32b-strict-1','status':'PASS' if fail==0 else 'FAIL','test_count':len(rows),'fail_count':fail,'missing_output_count':miss,'reports':['reports/control/current/adim32b_strict_results.csv']}
  (root/'reports/control/current/adim32b_strict_gate.json').write_text(json.dumps(gate,indent=2,ensure_ascii=False),encoding='utf-8')
  print(json.dumps(gate,indent=2,ensure_ascii=False))
  return 0 if fail==0 else 1

if __name__=='__main__':
  raise SystemExit(main())
