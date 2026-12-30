#!/usr/bin/env python3
"""Audit the uXBasic IDE command contract against the installed VS Code source."""
from __future__ import annotations
import json, re
from pathlib import Path

def find_uxb_root(start: Path) -> Path:
    for p in [start.resolve(), *start.resolve().parents]:
        if (p/'src').is_dir() and (p/'vscode-extension/package.json').is_file(): return p
        if (p/'uxb/src').is_dir() and (p/'uxb/vscode-extension/package.json').is_file(): return p/'uxb'
    raise SystemExit('uXBasic root not found')

def read(path: Path):
    try: return json.loads(path.read_text(encoding='utf-8'))
    except Exception: return {}

def main() -> int:
    root=find_uxb_root(Path('.')); out=root/'reports/vscode'; out.mkdir(parents=True,exist_ok=True)
    contract=read(root/'ide/uxb_ide_command_contract.json'); pkg=read(root/'vscode-extension/package.json')
    expected=[c.get('id') for c in contract.get('commands',[]) if c.get('id')]
    package=[c.get('command') for c in pkg.get('contributes',{}).get('commands',[]) if isinstance(c,dict) and c.get('command')]
    code='\n'.join(p.read_text(encoding='utf-8',errors='replace') for p in (root/'vscode-extension/src').glob('*.js'))
    rows=[]
    for cid in expected:
        rows.append({'id':cid,'in_package_commands':cid in package,'registered_in_source':cid in code})
    extra=sorted(set(package)-set(expected)); missing=[r for r in rows if not (r['in_package_commands'] and r['registered_in_source'])]
    report={'schema_version':'uxb-vscode-contract-audit-2','root':str(root),'expected_count':len(expected),'package_count':len(package),'missing_count':len(missing),'extra_package_commands':extra,'rows':rows,'missing':missing}
    (out/'vscode_contract_audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    md=['# uXBasic VS Code Contract Audit','',f"- expected: `{len(expected)}`",f"- package: `{len(package)}`",f"- missing: `{len(missing)}`",f"- extra: `{len(extra)}`",'','| command | package | registered |','|---|---:|---:|']
    md += [f"| `{r['id']}` | {r['in_package_commands']} | {r['registered_in_source']} |" for r in rows]
    (out/'vscode_contract_audit.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
    print('VSCODE_CONTRACT_AUDIT='+str(out/'vscode_contract_audit.md')); print('MISSING_COUNT='+str(len(missing)))
    return 1 if missing else 0
if __name__=='__main__': raise SystemExit(main())
