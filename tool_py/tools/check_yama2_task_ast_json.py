import json
import sys
from pathlib import Path

if len(sys.argv) < 2:
    print('Kullanim: python tools/tests/check_yama2_task_ast_json.py <ast_json>')
    sys.exit(2)

p = Path(sys.argv[1])
if not p.exists():
    print(f'AST JSON bulunamadi: {p}')
    sys.exit(2)

data = json.loads(p.read_text(encoding='utf-8'))
text = json.dumps(data, ensure_ascii=False)
need = ['EVENT_STMT', 'THREAD_STMT', 'PIPE_STMT']
missing = [x for x in need if x not in text]
if missing:
    print('Eksik node:', ', '.join(missing))
    sys.exit(1)
if 'Ana.Isci' not in text or 'Ana.Donustur' not in text:
    print('Qualified name bulunamadi: Ana.Isci / Ana.Donustur')
    sys.exit(1)
print('PASS: Yama 2 task AST ve qualified name izleri bulundu.')
