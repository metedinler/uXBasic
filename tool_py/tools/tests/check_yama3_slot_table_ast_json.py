import json, sys
from pathlib import Path

if len(sys.argv) < 2:
    print('usage: check_yama3_slot_table_ast_json.py <ast.json>')
    sys.exit(2)
path = Path(sys.argv[1])
if not path.exists():
    print(f'ERROR: AST JSON yok: {path}')
    sys.exit(1)

data = json.loads(path.read_text(encoding='utf-8', errors='ignore'))

def walk(x):
    if isinstance(x, dict):
        yield x
        for v in x.values():
            yield from walk(v)
    elif isinstance(x, list):
        for v in x:
            yield from walk(v)

nodes = list(walk(data))

def kind(n):
    return str(n.get('kind') or n.get('nodeKind') or '')

slot_tables = [n for n in nodes if kind(n) == 'SLOT_TABLE_STMT']
entries = [n for n in nodes if kind(n) == 'SLOT_BIND_ENTRY']
if not slot_tables:
    print('ERROR: SLOT_TABLE_STMT bulunamadi')
    sys.exit(1)
if len(entries) < 4:
    print(f'ERROR: En az 4 SLOT_BIND_ENTRY bekleniyordu, bulunan={len(entries)}')
    sys.exit(1)
texts = json.dumps(data, ensure_ascii=False).upper()
for needle in ['KAYDET', 'ISCI', 'HAT', 'GRUP', 'VERIGELDI', 'SENSOROKU', 'DONUSTUR', 'SAHAIZLEME']:
    if needle not in texts:
        print(f'ERROR: AST JSON icinde beklenen ad yok: {needle}')
        sys.exit(1)
for needle in ['EVENT', 'THREAD', 'PIPE', 'PARALEL']:
    if needle not in texts:
        print(f'ERROR: AST JSON icinde beklenen tur yok: {needle}')
        sys.exit(1)
print('OK: Yama-3 SLOT tablo AST denetimi gecti.')
