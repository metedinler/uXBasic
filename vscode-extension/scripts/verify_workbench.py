#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, py_compile, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]

def load(root: Path, rel: str):
    return json.loads((root / rel).read_text(encoding="utf-8"))

def main() -> int:
    ap=argparse.ArgumentParser()
    ap.add_argument('--extension', default=str(HERE))
    ap.add_argument('--source-root', default='')
    ns=ap.parse_args()
    root=Path(ns.extension).resolve()
    source=Path(ns.source_root).resolve() if ns.source_root else root.parent
    failures=[]; passes=[]
    for rel in ['package.json','language-configuration.json','snippets/uxbasic.json','templates/uxbasic.profiles.json','themes/uxbasic-dark-color-theme.json','syntaxes/uxbasic.tmLanguage.json','generated/language-surface.json']:
        try: load(root,rel)
        except Exception as e: failures.append(f'JSON {rel}: {e}')
    if failures:
        print('\n'.join('FAIL '+x for x in failures)); return 1
    pkg=load(root,'package.json'); surface=load(root,'generated/language-surface.json'); grammar=load(root,'syntaxes/uxbasic.tmLanguage.json')
    ids=[c['command'] for c in pkg['contributes']['commands']]
    if len(ids)!=len(set(ids)): failures.append('duplicate command ids')
    code='\n'.join(p.read_text(encoding='utf-8') for p in (root/'src').glob('*.js'))
    for cid in ids:
        if cid not in code: failures.append(f'command not registered: {cid}')
    counts=surface.get('counts',{})
    for key,minimum in [('keywords',200),('statements',70),('builtinFunctions',80),('builtinTypes',30),('operators',70),('preprocessor',100),('cliOptions',150)]:
        if int(counts.get(key,0))<minimum: failures.append(f'language surface too small: {key}={counts.get(key)}')
    grammar_text=json.dumps(grammar,ensure_ascii=False)
    for token in ['STRUCT','UNION','EVENT','THREAD','PARALEL','PIPE','SLOT','TRIGGER','F128','BIGDECIMAL','LISTADD','DICTSET','JS_BEGIN','WAT_BEGIN','WASM_HOST_JS_BEGIN']:
        if token not in grammar_text: failures.append(f'syntax token missing: {token}')
    for scope in ['support.function.command.uxbasic','support.function.builtin.string.uxbasic','support.function.builtin.math.uxbasic','support.function.builtin.collection.uxbasic','storage.type.structure.uxbasic','keyword.control.directive.uxbasic']:
        if scope not in grammar_text: failures.append(f'syntax scope missing: {scope}')
    target_text=json.dumps(surface.get('targets',{}),ensure_ascii=False)
    for token in ['uxjsrt.dll','uxwasmrt.dll','wat2wasm.exe','--emit-browser','--emit-wasm']:
        if token not in target_text: failures.append(f'target contract missing: {token}')
    expected=['src/uxbWorkspace.js','src/uxbProfiles.js','src/uxbProcess.js','src/uxbProjectTree.js','src/uxbProfilePanel.js','src/uxbWorkbench.js','src/uxbLibraryIndex.js','src/uxbLanguageFeatures.js','tools/sync_language_surface.py','tools/run_quickjs.py','tools/run_wasm.py','tools/run_uxb_terminal.ps1','media/uxbasic.svg']
    for rel in expected:
        if not (root/rel).exists(): failures.append(f'missing file: {rel}')
    run_command='uxbasic.runFileInTerminal'
    if run_command in ids:
        for menu in ['editor/context','explorer/context']:
            entries=pkg.get('contributes',{}).get('menus',{}).get(menu,[])
            if not any(entry.get('command')==run_command for entry in entries):
                failures.append(f'{run_command} missing from {menu}')
        workbench_text=(root/'src/uxbWorkbench.js').read_text(encoding='utf-8')
        for marker in ['async runFileInTerminal','ast.result.json','ast.terminal.txt','run_uxb_terminal.ps1']:
            if marker not in workbench_text and marker not in code:
                failures.append(f'terminal run marker missing: {marker}')
        runner_text=(root/'tools/run_uxb_terminal.ps1').read_text(encoding='utf-8') if (root/'tools/run_uxb_terminal.ps1').exists() else ''
        for marker in ['--run-report-json-out','Tee-Object','uxbasic.vscode_run_result.v1','terminalOutput']:
            if marker not in runner_text:
                failures.append(f'terminal runner contract missing: {marker}')
    language_text=(root/'src/uxbLanguageFeatures.js').read_text(encoding='utf-8')
    for marker in ['registerSignatureHelpProvider','registerDocumentLinkProvider','readJsonDiagnosticRecords','clearPrevious']:
        if marker not in language_text: failures.append(f'language service marker missing: {marker}')
    process_text=(root/'src/uxbProcess.js').read_text(encoding='utf-8')
    workbench_text=(root/'src/uxbWorkbench.js').read_text(encoding='utf-8')
    if 'function shellInvocation(' not in process_text: failures.append('shell invocation resolver missing')
    if 'shellInvocation' not in language_text or 'shellInvocation' not in workbench_text:
        failures.append('configured commands do not use the shell invocation resolver')
    if pkg['contributes']['configuration']['properties']['uxbasic.diagnosticsOnSave']['default'] is not False:
        failures.append('automatic full diagnostics must default to off for large projects')
    completion_start=language_text.find('provideCompletionItems()')
    hover_start=language_text.find('registerHoverProvider', completion_start)
    if completion_start >= 0 and 'index.rebuild(' in language_text[completion_start:hover_start]:
        failures.append('library index must not rebuild synchronously while completing')
    for js in sorted((root/'src').glob('*.js')):
        r=subprocess.run(['node','--check',str(js)],text=True,capture_output=True)
        if r.returncode: failures.append(f'node --check {js.name}: {r.stdout}{r.stderr}')
    for py in sorted((root/'tools').glob('*.py')):
        try: py_compile.compile(str(py),doraise=True)
        except Exception as e: failures.append(f'python syntax {py.name}: {e}')
    if (source/'src/parser/lexer/lexer_keyword_table.fbs').exists():
        for rel in surface.get('sources',{}).values():
            if not (source/rel).exists(): failures.append(f'source registry missing: {rel}')
    core_checks={
      'src/main_output_contract_bridge.fbs':['UXBOutputContractWriteDiagnosticList','UXBOutputContractPushFailureDiagnostic','vscodeDiagnosticsJsonOutPath'],
      'src/main_program_entry.fbs':['birlesik source-load diagnostics','birlesik preprocessor diagnostics','birlesik lexer diagnostics','birlesik parser diagnostics','birlesik semantic diagnostics'],
      'src/parser/parser/parser_diagnostic_bridge_adim16.fbs':['UXBParserDiagnosticLocationFromMessage','colonPos']}
    for rel,markers in core_checks.items():
        file=source/rel
        if not file.exists():
            file=root.parent/rel
        if not file.exists(): failures.append(f'core diagnostics file missing: {rel}'); continue
        text=file.read_text(encoding='utf-8',errors='replace')
        for marker in markers:
            if marker not in text: failures.append(f'core diagnostics marker missing: {rel}:{marker}')
    if failures:
        for item in failures: print('FAIL',item)
        print(f'SUMMARY pass=0 fail={len(failures)}'); return 1
    print(f"PASS commands={len(ids)}")
    print('PASS source-synchronized language surface '+json.dumps(counts,ensure_ascii=False))
    print('PASS QuickJS/WASM/browser target contracts')
    print('PASS compiler diagnostic JSON bridge')
    print('PASS JSON, JavaScript and Python syntax')
    print('SUMMARY pass=5 fail=0')
    return 0

if __name__=='__main__': raise SystemExit(main())
