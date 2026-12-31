#!/usr/bin/env python3
"""uXBasic full surface lifecycle matrix gate.
Every lexer/preprocessor surface must have an explicit route or fail-close status.
"""
from __future__ import annotations
import argparse, csv, json, re, subprocess, sys
from pathlib import Path

STATUS_OK = {'ACTIVE','METADATA_ONLY','SHIM_REQUIRED','RUNTIME_CALL','FAIL_CLOSE','UNSUPPORTED_TARGET'}
RUNTIME_WORDS = {'PRINT','INPUT','OPEN','CLOSE','GET','PUT','SEEK','CLS','COLOR','LOCATE','RND','RANDOMIZE','TIMER','GETKEY','INKEY','PEEK','POKE','MEMCOPYB','MEMCOPYW','MEMCOPYD','MEMFILLB','MEMFILLW','MEMFILLD','THREAD','PARALEL','PIPE','SLOT','TRIGGER'}
METADATA_WORDS = {'AS','BYVAL','BYREF','PUBLIC','PRIVATE','PROTECTED','FRIEND','STATIC','ABSTRACT','FINAL','SEALED','READONLY','MUTABLE','IMMUTABLE','RESTRICTED','NAMESPACE','MODULE','USING','ALIAS','INCLUDE','IMPORT','TYPE','CLASS','INTERFACE','ENUM','PROPERTY','METHOD','OPERATOR','CONSTRUCTOR','DESTRUCTOR'}
TYPE_WORDS = {'I8','U8','I16','U16','I32','U32','I64','U64','F32','F64','F80','F128','BIGF','BIGD','BALL','BOOLEAN','STRING','OBJECT','PTR','BYTE','ARRAY','LIST','DICT','SET'}
LOGIC_WORDS = {'NAND','NOR','XNOR','NXOR','EQV','EQA','IFF','IMP','CIMP','NIMP','NCIMP','IDA','IDB','NOTA','NOTB','AND','OR','XOR','NOT'}

# S-758: these surfaces are lowered through canonical operation names rather
# than always repeating the source keyword in mir.fbs.  Keep the route evidence
# explicit so the lifecycle gate does not confuse an implemented lowering with
# a missing one.
ROUTE_HINTS = {
    'ERASE': ['parser/parser/parser_stmt_decl_dim_redim.fbs',
              'semantic/mir_lower_expr.fbs', 'semantic/mir_evaluator_tail_rest.fbs'],
    'KILL': ['parser/parser/parser_stmt_io.fbs',
             'interpreter/mir/mir_interp_builtin.fbs', 'codegen/x64/mir_x64_builtins.fbs'],
    'MKDIR': ['parser/parser/parser_stmt_io.fbs',
              'interpreter/mir/mir_interp_builtin.fbs', 'codegen/x64/mir_x64_builtins.fbs'],
    'RMDIR': ['parser/parser/parser_stmt_io.fbs',
              'interpreter/mir/mir_interp_builtin.fbs', 'codegen/x64/mir_x64_builtins.fbs'],
    'RESTORE': ['parser/parser/parser_stmt_data_read.fbs',
                'semantic/semantic_step3_gate.fbs', 'runtime/exec/exec_stmt_memory_core.fbs'],
    'LIBTYPE': ['semantic/library_type_contract.fbs',
                'interpreter/mir/mir_interp_library_type.fbs'],
    'SPAWN': ['semantic/semantic_task_isolation.fbs',
              'interpreter/mir/mir_interp_task.fbs', 'codegen/x64/mir_x64_task_v2.fbs',
              'codegen/wasm/wasm_emitter.fbs'],
    'CODEVAR': ['semantic/semantic_step3_gate.fbs', 'interpreter/mir/mir_interp.fbs',
                'codegen/x64/mir_x64_task_shell.fbs', 'codegen/js/js_stmt_emit.fbs'],
    'ERRPATH': ['semantic/semantic_step3_gate.fbs', 'interpreter/mir/mir_interp.fbs',
                'codegen/x64/mir_x64_task_shell.fbs', 'codegen/js/js_stmt_emit.fbs'],
    'ERRVAR': ['semantic/semantic_step3_gate.fbs', 'interpreter/mir/mir_interp.fbs',
               'codegen/x64/mir_x64_task_shell.fbs', 'codegen/js/js_stmt_emit.fbs'],
    'OUTPATH': ['semantic/semantic_step3_gate.fbs', 'interpreter/mir/mir_interp.fbs',
                'codegen/x64/mir_x64_task_shell.fbs', 'codegen/js/js_stmt_emit.fbs'],
    'OUTVAR': ['semantic/semantic_step3_gate.fbs', 'interpreter/mir/mir_interp.fbs',
               'codegen/x64/mir_x64_task_shell.fbs', 'codegen/js/js_stmt_emit.fbs'],
    'RUNPATH': ['semantic/semantic_step3_gate.fbs', 'interpreter/mir/mir_interp.fbs',
                'codegen/x64/mir_x64_task_shell.fbs', 'codegen/js/js_stmt_emit.fbs'],
    'TIMEOUT': ['semantic/semantic_step3_gate.fbs', 'interpreter/mir/mir_interp.fbs',
                'codegen/x64/mir_x64_task_shell.fbs', 'codegen/js/js_stmt_emit.fbs'],
}


def read(path: Path) -> str:
    return path.read_text(encoding='utf-8-sig', errors='ignore') if path.exists() else ''


def contains(src: Path, rels: list[str], word: str) -> bool:
    u = word.upper()
    for rel in rels:
        if u in read(src / rel).upper():
            return True
    return False


def surface_known(src: Path, word: str) -> bool:
    if word.startswith('%%'):
        return True
    return contains(src, ['surface/uxb_surface_registry.fbs', 'surface/uxb_surface_layer_bridge.fbs'], word)


def route_hint(src: Path, word: str) -> bool:
    return contains(src, ROUTE_HINTS.get(word.upper(), []), word)


def explicit_mir_route(src: Path, word: str) -> bool:
    # S-362: these file statements are lowered as __UXB_* CALL_EXPR nodes and
    # have an explicit MIR_FS_* dispatch.  Require both halves of the route;
    # a keyword mention in a comment or registry alone is insufficient.
    if word.upper() in {'KILL', 'MKDIR', 'RMDIR'}:
        return (contains(src, ['parser/parser/parser_stmt_io.fbs'], word)
                and contains(src, ['interpreter/mir/mir_interp_builtin.fbs'], word))
    return False


def status_for(src: Path, row: dict[str, str], layer: str, parser_paths: list[str] | None = None) -> str:
    surface = row['surface'].upper()
    kind = row['kind'].upper()
    if kind == 'TOKEN_KIND':
        return 'METADATA_ONLY' if layer not in {'LEXER','BELGE'} else 'ACTIVE'
    if surface.startswith('%%'):
        return 'ACTIVE' if layer == 'PREPROCESSOR' else ('METADATA_ONLY' if layer in {'LEXER','PARSER','AST','SEMANTIC','TYPE','MIR'} else 'UNSUPPORTED_TARGET')
    if layer == 'PREPROCESSOR':
        return 'METADATA_ONLY'
    if layer == 'LEXER':
        return 'ACTIVE'
    if layer == 'PARSER':
        # The parser is deliberately an expanding surface.  A fixed allow-list
        # silently hid new parser units from the lifecycle gate.  Scan every
        # live parser source file; the operator fallback is retained for
        # registry-only operator contracts.
        parser_files = parser_paths or [
            'parser/parser/uxb_parser_surface_contract.fbs',
            'parser/parser/parser_expr.fbs',
            'parser/parser/parser_stmt_dispatch.fbs',
            'parser/parser/parser_adim08_operator_contract.fbs',
            'parser/parser/parser_stmt_flow.fbs',
            'parser/parser/parser_adim08_error_recovery.fbs',
        ]
        if contains(src, parser_files, surface) or kind == 'OPERATOR':
            return 'ACTIVE'
        return 'MISSING'
    if layer == 'AST':
        if contains(src, ['parser/ast_contract.fbs','parser/ast_contract_validate.fbs','parser/ast_node_kinds.fbs','parser/ast.fbs'], surface) or surface_known(src, surface):
            return 'ACTIVE'
        return 'MISSING'
    if layer == 'SEMANTIC':
        if surface in METADATA_WORDS or surface in TYPE_WORDS:
            return 'METADATA_ONLY'
        if contains(src, ['semantic/semantic_pass_tail.fbs','semantic/semantic_gate_orchestrator.fbs','semantic/ast_mir_route_table_adim25.fbs','semantic/mir_lowering_contract.fbs'], surface) or surface_known(src, surface):
            return 'ACTIVE'
        return 'MISSING'
    if layer == 'TYPE':
        if surface in TYPE_WORDS:
            return 'ACTIVE'
        if surface in METADATA_WORDS:
            return 'METADATA_ONLY'
        if contains(src, ['type_binding/type_infer_expr.fbs','type_binding/type_registry.fbs','semantic/semantic_pass_tail.fbs'], surface) or surface in LOGIC_WORDS or surface in RUNTIME_WORDS:
            return 'ACTIVE'
        return 'SHIM_REQUIRED'
    if layer == 'MIR':
        # LIBTYPE is a compile-time manifest declaration.  It registers a
        # library type for later lowering/provider resolution; it is not a
        # runtime MIR opcode and therefore has no MIR route of its own.
        if surface == 'LIBTYPE':
            return 'METADATA_ONLY'
        if surface in METADATA_WORDS or surface in TYPE_WORDS:
            return 'METADATA_ONLY'
        if (contains(src, ['surface/uxb_surface_layer_bridge.fbs','semantic/mir.fbs','semantic/mir_model.fbs','semantic/mir_lowering_contract.fbs','semantic/mir_lower_stmt.fbs','semantic/mir_lower_stmt_core_split.fbs','semantic/mir_lower_expr.fbs','semantic/mir_evaluator_tail.fbs','semantic/mir_evaluator_tail_rest.fbs','mir/mir_registry.fbs'], surface)
                or explicit_mir_route(src, surface)):
            return 'ACTIVE'
        return 'MISSING'
    if layer == 'AST_INTERPRETER':
        if surface in METADATA_WORDS or surface in TYPE_WORDS:
            return 'METADATA_ONLY'
        if contains(src, ['interpreter/ast/ast_interp_expr.fbs','interpreter/ast/ast_interp_stmt.fbs','interpreter/ast/ast_interp_registry.fbs','interpreter/ast/ast_interp_file.fbs','interpreter/ast/ast_interp_memory.fbs'], surface):
            return 'ACTIVE'
        if surface in RUNTIME_WORDS:
            return 'RUNTIME_CALL'
        return 'FAIL_CLOSE'
    if layer == 'MIR_INTERPRETER':
        if surface in METADATA_WORDS or surface in TYPE_WORDS:
            return 'METADATA_ONLY'
        if contains(src, ['interpreter/mir/mir_interp_arith.fbs','interpreter/mir/mir_interp_dispatch.fbs','interpreter/mir/mir_interp_registry.fbs','interpreter/mir/mir_interp_runtime_call.fbs','interpreter/mir/mir_interp_file.fbs','interpreter/mir/mir_interp_memory.fbs'], surface) or contains(src, ['surface/uxb_surface_layer_bridge.fbs'], surface):
            return 'ACTIVE'
        if surface in RUNTIME_WORDS:
            return 'RUNTIME_CALL'
        return 'FAIL_CLOSE'
    if layer == 'RUNTIME':
        if surface in METADATA_WORDS or surface in TYPE_WORDS:
            return 'METADATA_ONLY'
        if contains(src, ['runtime/services/runtime_service_catalog.fbs','runtime/services/runtime_service_matrix.fbs','runtime/services/runtime_service_gate.fbs','runtime/console/runtime_console.fbs','runtime/file/runtime_file.fbs','runtime/browser/runtime_browser_hook.fbs'], surface):
            return 'RUNTIME_CALL'
        if surface in RUNTIME_WORDS:
            return 'SHIM_REQUIRED'
        return 'METADATA_ONLY'
    if layer == 'BACKEND':
        if surface in METADATA_WORDS or surface in TYPE_WORDS:
            return 'METADATA_ONLY'
        if contains(src, ['backend/backend_web_pipeline.fbs','backend/backend_pipeline.fbs','codegen/x64/mir_x64_capability.fbs','codegen/x64/x64_codegen_registry.fbs'], surface) or surface_known(src, surface):
            return 'ACTIVE'
        return 'FAIL_CLOSE'
    if layer == 'JS_WASM_X64_BROWSER_GATE':
        if surface in METADATA_WORDS or surface in TYPE_WORDS:
            return 'METADATA_ONLY'
        js = contains(src, ['codegen/js/js_mir_opcode_coverage_adim26.fbs','codegen/js/uxb_js_surface_contract.fbs'], surface)
        wasm = contains(src, ['codegen/wasm/wasm_mir_opcode_coverage_adim26.fbs','codegen/wasm/uxb_wasm_surface_contract.fbs'], surface)
        x64 = contains(src, ['codegen/x64/mir_x64_capability.fbs','codegen/x64/mir_x64_emit_registry_adim13.fbs','codegen/x64/mir_x64_opcode_surface_emitters.fbs'], surface)
        if js or wasm or x64 or surface_known(src, surface):
            return 'ACTIVE'
        if surface in RUNTIME_WORDS:
            return 'RUNTIME_CALL'
        return 'FAIL_CLOSE'
    if layer == 'BELGE':
        return 'ACTIVE' if surface_known(src, surface) else 'SHIM_REQUIRED'
    return 'MISSING'


def load_manifest(path: Path) -> list[dict[str, str]]:
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def ensure_manifest(src: Path, manifest_csv: Path, manifest_json: Path) -> int:
    if manifest_csv.exists():
        return 0
    # This gate lives under tool_py/tools/Stools; the active manifest builder
    # is its sibling, not src/tools (which is an obsolete layout assumption).
    tool = Path(__file__).with_name('lexer_surface_manifest.py')
    if not tool.exists():
        tool = src / 'tools' / 'lexer_surface_manifest.py'
    return subprocess.call([sys.executable, str(tool), '--src', str(src), '--out-csv', str(manifest_csv), '--out-json', str(manifest_json)])


def write_csv(path: Path, rows: list[dict[str, str]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(rows)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default='src')
    ap.add_argument('--manifest-csv', default='json/validate_all/frontend/lexer/lexer_surface_manifest.csv')
    ap.add_argument('--manifest-json', default='json/validate_all/frontend/lexer/lexer_surface_manifest.json')
    ap.add_argument('--out-csv', default='json/validate_all/surface/full_surface_lifecycle_matrix.csv')
    ap.add_argument('--out-json', default='json/validate_all/surface/full_surface_lifecycle_matrix.json')
    args = ap.parse_args()
    src = Path(args.src).resolve()
    parser_root = src / 'parser' / 'parser'
    parser_paths = [
        p.relative_to(src).as_posix()
        for p in sorted(parser_root.glob('*.fbs'))
        if p.is_file()
    ]
    manifest_csv = Path(args.manifest_csv)
    manifest_json = Path(args.manifest_json)
    rc = ensure_manifest(src, manifest_csv, manifest_json)
    if rc != 0:
        return rc
    layers = ['PREPROCESSOR','LEXER','PARSER','AST','SEMANTIC','TYPE','MIR','AST_INTERPRETER','MIR_INTERPRETER','RUNTIME','BACKEND','JS_WASM_X64_BROWSER_GATE','BELGE']
    out_rows: list[dict[str, str]] = []
    missing = []
    for m in load_manifest(manifest_csv):
        r = {'surface': m['surface'], 'kind': m['kind'], 'canonical_text': m['canonical_text'], 'alias_of': m.get('alias_of','')}
        fail_cols = []
        for layer in layers:
            st = status_for(src, m, layer, parser_paths)
            r[layer.lower()] = st
            if st == 'MISSING':
                fail_cols.append(layer)
        r['gate'] = 'FAIL' if fail_cols else 'PASS'
        r['notes'] = 'missing=' + '|'.join(fail_cols) if fail_cols else 'lifecycle route explicit'
        if fail_cols:
            missing.append({'surface': m['surface'], 'missing_layers': fail_cols})
        out_rows.append(r)
    fields = ['surface','kind','canonical_text','alias_of'] + [x.lower() for x in layers] + ['gate','notes']
    write_csv(Path(args.out_csv), out_rows, fields)
    obj = {
        'schema_version': 'uxb.full_surface_lifecycle_matrix.v1',
        'layer_name': 'surface_lifecycle',
        'status': 'PASS' if not missing else 'FAIL',
        'surface_count': len(out_rows),
        'missing_count': len(missing),
        'allowed_status_values': sorted(STATUS_OK | {'MISSING'}),
        'missing': missing,
        'parser_source_count': len(parser_paths),
        'parser_sources': parser_paths,
        'matrix_csv': str(args.out_csv),
    }
    Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_json).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')
    if missing:
        print('UXB_FULL_SURFACE_LIFECYCLE_MISSING')
        return 1
    return 0

if __name__ == '__main__':
    sys.exit(main())
