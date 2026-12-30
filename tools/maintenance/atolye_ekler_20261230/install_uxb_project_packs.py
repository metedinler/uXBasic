#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""install_uxb_project_packs.py
30 uXBasic proje paketini xtestx/project_packs altina kurar.
"""
from pathlib import Path
import argparse, shutil, json, zipfile, sys

def copytree(src: Path, dst: Path, clean=False):
    if clean and dst.exists(): shutil.rmtree(dst)
    dst.mkdir(parents=True, exist_ok=True)
    for item in src.iterdir():
        d=dst/item.name
        if item.is_dir(): copytree(item,d,clean=False)
        else:
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item,d)

def main():
    ap=argparse.ArgumentParser(description='uXBasic 30 proje paket testlerini kur')
    ap.add_argument('--root',default='.',help='uXBasic proje koku')
    ap.add_argument('--tests',default='xtestx',help='xtestx/tests klasoru')
    ap.add_argument('--clean-project-packs',action='store_true',help='Mevcut project_packs klasorunu temizle')
    args=ap.parse_args()
    root=Path(args.root).resolve(); tests=(root/args.tests).resolve()
    if not tests.exists(): raise SystemExit(f'Hedef test klasoru yok: {tests}')
    here=Path(__file__).resolve().parent
    candidates=[here/'ready_to_copy', root/'uxb_project_packs_toolkit'/'ready_to_copy', here]
    src=None
    for c in candidates:
        if (c/'project_packs'/'_expected'/'project_pack_manifest.json').exists(): src=c; break
    if src is None:
        z=root/'uxb_project_packs_30_paket.zip'
        if z.exists():
            tmp=root/'_tmp_project_packs_extract'
            if tmp.exists(): shutil.rmtree(tmp)
            with zipfile.ZipFile(z,'r') as zz: zz.extractall(tmp)
            for c in [tmp/'uxb_project_packs_toolkit'/'ready_to_copy', tmp/'ready_to_copy']:
                if (c/'project_packs'/'_expected'/'project_pack_manifest.json').exists(): src=c; break
        if src is None: raise SystemExit('ready_to_copy/project_packs bulunamadi. Zipi ac veya installer yaninda calistir.')
    copytree(src/'project_packs', tests/'project_packs', clean=args.clean_project_packs)
    copytree(src/'_runners', tests/'_runners', clean=False)
    manifest=tests/'project_packs'/'_expected'/'project_pack_manifest.json'
    data=json.loads(manifest.read_text(encoding='utf-8'))
    print(json.dumps({'status':'OK','installed_packages':data.get('package_count'),'manifest':str(manifest),'runner':str(tests/'_runners'/'run_xtestx_project_packs.py'),'next_command':f'python {args.tests}\\_runners\\run_xtestx_project_packs.py --root . --tests {args.tests}'},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
