#!/usr/bin/env python3
from pathlib import Path
import argparse, shutil
root=Path(__file__).resolve().parents[2]
ap=argparse.ArgumentParser()
ap.add_argument('--apply',action='store_true')
args=ap.parse_args()
patterns=[]
for base in [root/'uxb/dist', root/'uxb/tmp']:
    if base.exists(): patterns.append(base)
for p in (root/'uxb/tests').rglob('*') if (root/'uxb/tests').exists() else []:
    if p.is_dir() and (p.name.lower().startswith('out') or p.name.lower().startswith('diag')):
        patterns.append(p)
for p in patterns:
    print(('DELETE ' if args.apply else 'DRYRUN ')+str(p))
    if args.apply: shutil.rmtree(p, ignore_errors=True)
