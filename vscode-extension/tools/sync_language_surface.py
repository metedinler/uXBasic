#!/usr/bin/env python3
"""Generate VS Code language assets directly from the uXBasic lexer/parser sources."""
from __future__ import annotations
import argparse, json, re
from pathlib import Path
from datetime import datetime, timezone

TYPE_NAMES = {
    'I8','U8','I16','U16','I32','U32','I64','U64','F32','F64','F80','F128',
    'BIGF','BIGD','BIGFLOAT','BIGDECIMAL','BIGINT','BALL','BOOLEAN','STRING',
    'OBJECT','PTR','STRPTR','WSTRPTR','HANDLE','VOID','ANY','VARIANT'
}
DATA_STRUCTURES = {'ARRAY','LIST','DICT','SET','TYPE','STRUCT','UNION','CLASS','INTERFACE','ENUM','OBJECT'}
MODIFIERS = {
    'PUBLIC','PRIVATE','PROTECTED','RESTRICTED','FRIEND','READONLY','MUTABLE','IMMUTABLE',
    'ABSTRACT','FINAL','SEALED','STATIC','VIRTUAL','OVERRIDE','CONSTRUCTOR','DESTRUCTOR',
    'PROPERTY','METHOD','MAGIC','MIXIN','DECORATOR','IMPLEMENTS','OPERATOR','BYREF','BYVAL',
    'CDECL','STDCALL','FASTCALL','THISCALL','VECTORCALL','WIN64','SYSTEM','ABI','PACK','ALIGN'
}
CONTROL = {
    'IF','THEN','ELSE','ELSEIF','END','SELECT','CASE','IS','FOR','TO','STEP','NEXT','DO','LOOP',
    'WHILE','WEND','UNTIL','EXIT','EACH','IN','TRY','CATCH','FINALLY','THROW','ASSERT','RETURN',
    'GOTO','GOSUB'
}
CONCURRENCY = {'EVENT','THREAD','PARALEL','PIPE','SLOT','TRIGGER','ON','OFF'}
DECLARATIONS = {
    'DECLARE','SUB','FUNCTION','DIM','REDIM','CONST','TYPE','STRUCT','UNION','CLASS','INTERFACE',
    'ENUM','NAMESPACE','MODULE','MAIN','USING','ALIAS','INCLUDE','IMPORT','DEFINT','DEFLNG',
    'DEFSNG','DEFDBL','DEFEXT','DEFSTR','DEFBYT'
}
CONSTANTS = {'TRUE','FALSE','ZERO','ONE'}
CALL_LIKE = {
    'TIMER','LOF','EOF','LEN','MID','STR','VAL','ABS','INT','UCASE','LCASE','ASC','CHR','LTRIM',
    'RTRIM','STRING','SPACE','SGN','SQRT','SQR','SIN','COS','TAN','ATN','EXP','LOG','INKEY',
    'GETKEY','VARPTR','SADD','LPTR','CODEPTR','SIZEOF','OFFSETOF','CINT','CLNG','CDBL','CSNG',
    'FIX','RND','PEEKB','PEEKW','PEEKD'
}
USAGE = {
    'IF': 'IF condition THEN ... [ELSE ...] END IF',
    'FOR': 'FOR i = start TO finish [STEP n] ... NEXT',
    'FUNCTION': 'FUNCTION Name(args...) AS Type ... END FUNCTION',
    'SUB': 'SUB Name(args...) ... END SUB',
    'STRUCT': 'STRUCT Name ABI C [PACK n] [ALIGN n] ... END STRUCT',
    'UNION': 'UNION Name ABI C [PACK n] [ALIGN n] ... END UNION',
    'EVENT': 'EVENT Name(args...) ... END EVENT',
    'PIPE': 'PIPE Name(args...) AS Type ... END PIPE',
    'THREAD': 'THREAD Name(args...) ... END THREAD',
    'PARALEL': 'PARALEL Name(args...) ... END PARALEL',
    'TRIGGER': 'TRIGGER EVENT Name, arg1, arg2',
    'DECLARE': 'DECLARE FUNCTION Name(args...) AS Type LIB "library.dll"',
    'IMPORT': 'IMPORT(C|CPP|ASM, "path")',
    'INCLUDE': 'INCLUDE "path"',
    'SHELL': 'SHELL command$ [TIMEOUT sec] [OUTVAR name] [ERRVAR name]',
    'CALL': 'CALL routine(args...) or CALL(DLL/API, ...)',
    'PRINT': 'PRINT expression [, expression ...]',
    'DIM': 'DIM name AS Type',
    'REDIM': 'REDIM array(bounds...) AS Type',
    'OPEN': 'OPEN path FOR mode AS #handle',
    'SIZEOF': 'SIZEOF(TypeOrValue)',
    'OFFSETOF': 'OFFSETOF(TypeName, "field")',
}

def read(path: Path) -> str:
    return path.read_text(encoding='utf-8', errors='replace')

def quoted_case_values(text: str) -> list[str]:
    values: list[str] = []
    for line in text.splitlines():
        s = line.strip()
        if not s.lower().startswith('case '):
            continue
        values.extend(re.findall(r'"([^"]+)"', s))
    return values

def parse_keywords(root: Path) -> list[str]:
    text = read(root/'src/parser/lexer/lexer_keyword_table.fbs')
    m = re.search(r'Private Function IsKeyword\b(.*?)End Function', text, re.S|re.I)
    vals = quoted_case_values(m.group(1) if m else text)
    return sorted({v.upper() for v in vals})

def function_body(text: str, function_name: str) -> str:
    m = re.search(rf'(?:Private\s+)?Function\s+{re.escape(function_name)}\b(.*?)End\s+Function', text, re.S | re.I)
    return m.group(1) if m else ''

def parse_builtin_types(root: Path) -> list[str]:
    text = read(root/'src/parser/parser/parser_shared.fbs')
    vals = quoted_case_values(function_body(text, 'IsBuiltinTypeKeyword'))
    return sorted({v.upper() for v in vals} | TYPE_NAMES)

def parse_builtin_functions(root: Path, builtin_types: set[str]):
    text = read(root/'src/runtime/memory_exec.fbs')
    builtin_body = function_body(text, 'ExecIsBuiltinCallName')
    selected = re.search(r'Select\s+Case.*?(Case\s+.*?Return\s+1)', builtin_body, re.S | re.I)
    names = sorted({v.upper() for v in re.findall(r'"([^"]+)"', selected.group(1) if selected else builtin_body)})
    eval_body = function_body(text, 'ExecEvalBuiltinCall')
    groups = {name: [] for name in ['ffi','layout','conversion','math','string','time','file','keyboard','memory','pointer','collection','bigNumber','other']}
    math_names = {'LEN','ABS','INT','SGN','VAL','ASC','FIX','SQR','SQRT','SIN','COS','TAN','ATN','EXP','LOG'}
    conversion_names = set(builtin_types) | {'BOOL','CINT','CLNG','CDBL','CSNG'}
    for name in names:
        if name in {'DLL','API','CALL'}: group='ffi'
        elif name in {'SIZEOF','OFFSETOF','INSTANCEOF'}: group='layout'
        elif name in {'BIGINIT','BIGF','BIGD','BALL','BIGI','BIGINT','EXTFP','FP80','FP128'}: group='bigNumber'
        elif name in conversion_names: group='conversion'
        elif name in math_names: group='math'
        elif name in {'UCASE','LCASE','LTRIM','RTRIM','TRIM','LEFT','RIGHT','MID','INSTR','SPACE','STRING','CHR','STR'}: group='string'
        elif name in {'RND','TIMER'}: group='time'
        elif name in {'LOF','EOF'}: group='file'
        elif name in {'INKEY','GETKEY'}: group='keyboard'
        elif name in {'PEEK','PEEKB','PEEKW','PEEKD'}: group='memory'
        elif name in {'VARPTR','SADD','LPTR','CODEPTR'}: group='pointer'
        elif name.startswith(('LIST','DICT','SET')): group='collection'
        else: group='other'
        groups[group].append(name)
    # Keep only groups that are evidenced by the dispatch function or the canonical builtin list.
    dispatch_upper = eval_body.upper()
    for key in list(groups):
        groups[key] = sorted({n for n in groups[key] if n in dispatch_upper or n in names})
    return names, groups

def parse_statements(root: Path):
    text = read(root/'src/parser/parser/parser_stmt_registry.fbs')
    rows=[]
    for kw, handler, look, look_handler in re.findall(
        r'AddStatementDispatchEntry\s+"([^"]+)"\s*,\s*([A-Z0-9_]+)\s*,\s*"([^"]*)"\s*,\s*([A-Z0-9_]+|0)', text, re.I):
        rows.append({'keyword':kw.upper(),'handler':handler.upper(),'lookahead':look.upper(),'lookaheadHandler':look_handler.upper()})
    handler_map={}
    for handler, parser in re.findall(r'Case\s+(STMT_HANDLER_[A-Z0-9_]+)\s*\r?\n\s*Return\s+(Parse[A-Za-z0-9_]+)', text, re.I):
        handler_map[handler.upper()]=parser
    for r in rows:
        r['parser']=handler_map.get(r['handler'],'')
    return rows

def parse_preprocessor(root: Path) -> list[str]:
    text=read(root/'src/preprocessor/preprocess_parser.fbs')
    m=re.search(r'Function\s+UXBPreCommandKnown\b(.*?)End Function', text, re.S|re.I)
    vals=quoted_case_values(m.group(1) if m else text)
    return sorted({v.upper() for v in vals if v.upper()!='PP'} | {'PP'})

def parse_operators(root: Path) -> list[str]:
    text=read(root/'src/parser/parser/parser_adim08_operator_contract.fbs')
    vals=quoted_case_values(text)
    keep=[]
    for v in vals:
        u=v.upper()
        if re.fullmatch(r'[A-Z][A-Z0-9_]*', u) or re.search(r'[^A-Za-z0-9_]', v):
            keep.append(u)
    return sorted(set(keep), key=lambda x:(x.isalpha(), x))

def parse_cli(root: Path):
    text=read(root/'src/cli/cli_registry_adim41.fbs')
    indices=sorted({int(x) for x in re.findall(r'items\((\d+)\)\.longName', text)})
    rows=[]
    for i in indices:
        def field(name):
            m=re.search(rf'items\({i}\)\.{name}\s*=\s*"([^"]*)"', text)
            return m.group(1) if m else ''
        long_name=field('longName')
        if not long_name: continue
        rows.append({
            'name':long_name,'short':field('shortName'),'status':field('statusText'),
            'layer':field('layerText'),'expectedExtension':field('expectedExt'),
            'example':field('examplePath'),'vscodeUse':field('vscodeUse'),
            'validation':field('validationText'),
            'removed': bool(re.search(rf'items\({i}\)\.isRemoved\s*=\s*1', text)),
            'needsValue': bool(re.search(rf'items\({i}\)\.needsValue\s*=\s*1', text)),
            'producesFile': bool(re.search(rf'items\({i}\)\.producesFile\s*=\s*1', text)),
        })
    return rows

def regex_words(words):
    items=sorted(set(words), key=lambda x:(-len(x),x))
    return r'(?i)\b(?:'+'|'.join(re.escape(x) for x in items)+r')\b' if items else r'(?!)'

def grammar(surface):
    c=surface['categories']
    symbolic=[x for x in c['operators'] if not re.fullmatch(r'[A-Z][A-Z0-9_]*',x)]
    word_ops=[x for x in c['operators'] if re.fullmatch(r'[A-Z][A-Z0-9_]*',x)]
    groups=c.get('functionGroups',{})
    abi_modifiers={'ABI','PACK','ALIGN','CDECL','STDCALL','FASTCALL','THISCALL','VECTORCALL','WIN64','SYSTEM','BYREF','BYVAL'}
    ordinary_modifiers=[x for x in c['modifiers'] if x not in abi_modifiers]
    def fn_rule(group, scope):
        return {'patterns':[{'name':scope,'match':regex_words(groups.get(group,[]))}]}
    return {
      '$schema':'https://raw.githubusercontent.com/martinring/tmlanguage/master/tmlanguage.json',
      'name':'uXBasic','scopeName':'source.uxbasic',
      'patterns':[{'include':'#comments'},{'include':'#rawBlocks'},{'include':'#preprocessor'},
                  {'include':'#strings'},{'include':'#numbers'},{'include':'#functionDeclaration'},
                  {'include':'#typeDeclaration'},{'include':'#structures'},{'include':'#types'},
                  {'include':'#concurrency'},{'include':'#control'},{'include':'#abiModifiers'},
                  {'include':'#modifiers'},{'include':'#declarations'},
                  {'include':'#stringFunctions'},{'include':'#mathFunctions'},
                  {'include':'#memoryFunctions'},{'include':'#collectionFunctions'},
                  {'include':'#ioFunctions'},{'include':'#ffiFunctions'},
                  {'include':'#conversionFunctions'},{'include':'#bigNumberFunctions'},
                  {'include':'#builtins'},{'include':'#constants'},
                  {'include':'#wordOperators'},{'include':'#symbolOperators'},
                  {'include':'#statements'},{'include':'#functionCall'}],
      'repository':{
        'comments':{'patterns':[{'name':'comment.line.apostrophe.uxbasic','match':r"(?i)(?:^|\s)'(?![^']*').*$"},{'name':'comment.line.rem.uxbasic','match':r'(?i)^\s*REM\b.*$'}]},
        'rawBlocks':{'patterns':[{'name':'meta.embedded.block.uxbasic','begin':r'(?i)^\s*%%(?:JS|WAT|WASM_HOST_JS|HTML|CSS|JSON|MD)_BEGIN\b','end':r'(?i)^\s*%%(?:JS|WAT|WASM_HOST_JS|HTML|CSS|JSON|MD)_END\b'}]},
        'preprocessor':{'patterns':[{'name':'meta.preprocessor.uxbasic','match':r'(?i)^(\s*)(%%)('+'|'.join(re.escape(x) for x in c['preprocessor'])+r')\b','captures':{'2':{'name':'punctuation.definition.preprocessor.uxbasic'},'3':{'name':'keyword.control.directive.uxbasic'}}}]},
        'strings':{'patterns':[{'name':'string.quoted.double.uxbasic','begin':'"','end':'"','patterns':[{'name':'constant.character.escape.uxbasic','match':r'\\.'}]}]},
        'numbers':{'patterns':[{'name':'constant.numeric.hex.uxbasic','match':r'(?i)\b(?:0x|&H)[0-9A-F]+\b'},{'name':'constant.numeric.binary.uxbasic','match':r'(?i)\b(?:0b|&B)[01]+\b'},{'name':'constant.numeric.octal.uxbasic','match':r'(?i)\b(?:0o|&O)[0-7]+\b'},{'name':'constant.numeric.float.uxbasic','match':r'(?i)(?<![A-Za-z_])(?:\d+\.\d*|\.\d+)(?:[Ee][+-]?\d+)?[!#FDR]?'},{'name':'constant.numeric.integer.uxbasic','match':r'(?i)(?<![A-Za-z_])\d+(?:[Ee][+-]?\d+)?[%&@]?' }]},
        'functionDeclaration':{'patterns':[{'match':r'(?i)\b(FUNCTION|SUB|EVENT|PIPE|THREAD|PARALEL)\s+([A-Za-z_][A-Za-z0-9_.]*)','captures':{'1':{'name':'keyword.declaration.uxbasic'},'2':{'name':'entity.name.function.uxbasic'}}}]},
        'typeDeclaration':{'patterns':[{'match':r'(?i)\b(TYPE|STRUCT|UNION|CLASS|INTERFACE|ENUM)\s+([A-Za-z_][A-Za-z0-9_.]*)','captures':{'1':{'name':'storage.type.structure.uxbasic'},'2':{'name':'entity.name.type.uxbasic'}}}]},
        'structures':{'patterns':[{'name':'storage.type.structure.uxbasic','match':regex_words(c['dataStructures'])}]},
        'types':{'patterns':[{'name':'storage.type.uxbasic','match':regex_words(c['types'])}]},
        'concurrency':{'patterns':[{'name':'keyword.other.concurrent.uxbasic','match':regex_words(c['concurrency'])}]},
        'control':{'patterns':[{'name':'keyword.control.uxbasic','match':regex_words(c['control'])}]},
        'abiModifiers':{'patterns':[{'name':'storage.modifier.abi.uxbasic','match':regex_words(abi_modifiers)}]},
        'modifiers':{'patterns':[{'name':'storage.modifier.uxbasic','match':regex_words(ordinary_modifiers)}]},
        'declarations':{'patterns':[{'name':'keyword.declaration.uxbasic','match':regex_words(c['declarations'])}]},
        'stringFunctions':fn_rule('string','support.function.builtin.string.uxbasic'),
        'mathFunctions':fn_rule('math','support.function.builtin.math.uxbasic'),
        'memoryFunctions':{'patterns':[{'name':'support.function.builtin.memory.uxbasic','match':regex_words(groups.get('memory',[])+groups.get('pointer',[])+groups.get('layout',[]))}]},
        'collectionFunctions':fn_rule('collection','support.function.builtin.collection.uxbasic'),
        'ioFunctions':{'patterns':[{'name':'support.function.builtin.io.uxbasic','match':regex_words(groups.get('file',[])+groups.get('keyboard',[])+groups.get('time',[]))}]},
        'ffiFunctions':fn_rule('ffi','support.function.builtin.ffi.uxbasic'),
        'conversionFunctions':fn_rule('conversion','support.function.builtin.conversion.uxbasic'),
        'bigNumberFunctions':fn_rule('bigNumber','support.function.builtin.bignumber.uxbasic'),
        'builtins':{'patterns':[{'name':'support.function.builtin.uxbasic','match':regex_words(c['functions'])}]},
        'constants':{'patterns':[{'name':'constant.language.uxbasic','match':regex_words(c['constants'])}]},
        'wordOperators':{'patterns':[{'name':'keyword.operator.word.uxbasic','match':regex_words(word_ops)}]},
        'symbolOperators':{'patterns':[{'name':'keyword.operator.symbol.uxbasic','match':'(?:'+'|'.join(re.escape(x) for x in sorted(symbolic,key=len,reverse=True))+')'}]},
        'statements':{'patterns':[{'name':'support.function.command.uxbasic','match':regex_words(c['statements'])}]},
        'functionCall':{'patterns':[{'name':'entity.name.function.call.uxbasic','match':r'(?i)\b[A-Za-z_][A-Za-z0-9_.]*(?=\s*\()'}]},
      }
    }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--root', required=True)
    ap.add_argument('--extension-root', required=True)
    args=ap.parse_args()
    root=Path(args.root).resolve(); ext=Path(args.extension_root).resolve()
    keywords=parse_keywords(root)
    builtin_types=parse_builtin_types(root)
    builtin_functions,function_groups=parse_builtin_functions(root,set(builtin_types))
    stmt_rows=parse_statements(root); statements=sorted({r['keyword'] for r in stmt_rows})
    operators=parse_operators(root); pre=parse_preprocessor(root); cli=parse_cli(root)
    word_ops={x for x in operators if re.fullmatch(r'[A-Z][A-Z0-9_]*',x)}
    functions=builtin_functions
    categories={
      'allKeywords':keywords,'statements':statements,'declarations':sorted(set(keywords)&DECLARATIONS),
      'control':sorted(set(keywords)&CONTROL),'concurrency':sorted(set(keywords)&CONCURRENCY),
      'types':builtin_types,'dataStructures':sorted(DATA_STRUCTURES),
      'modifiers':sorted(set(keywords)&MODIFIERS),'constants':sorted(CONSTANTS),
      'functions':builtin_functions,'functionGroups':function_groups,'operators':operators,'preprocessor':pre,
      'otherKeywords':sorted(set(keywords)-set(statements)-TYPE_NAMES-MODIFIERS-CONTROL-CONCURRENCY-word_ops-CONSTANTS-set(functions)),
    }
    docs={}
    for cat, vals in categories.items():
        if cat == 'functionGroups': continue
        for v in vals:
            if isinstance(v, str): docs.setdefault(v, {'name':v,'category':cat,'usage':USAGE.get(v, (v+'(...)' if cat == 'functions' else '')),'source':'compiler source registry'})
    for row in stmt_rows:
        d=docs.setdefault(row['keyword'],{'name':row['keyword']})
        d.update({'category':'statements','handler':row['handler'],'parser':row['parser'],'lookahead':row['lookahead'],'usage':USAGE.get(row['keyword'],'')})
    surface={
      'schema':'uxbasic.vscode.language-surface.v2','generatedAt':datetime.now(timezone.utc).isoformat(),
      'sourceRoot':str(root),'sources':{
        'lexer':'src/parser/lexer/lexer_keyword_table.fbs','statements':'src/parser/parser/parser_stmt_registry.fbs',
        'operators':'src/parser/parser/parser_adim08_operator_contract.fbs','preprocessor':'src/preprocessor/preprocess_parser.fbs',
        'cli':'src/cli/cli_registry_adim41.fbs','builtinTypes':'src/parser/parser/parser_shared.fbs','builtinFunctions':'src/runtime/memory_exec.fbs'},
      'counts':{'keywords':len(keywords),'statements':len(statements),'builtinFunctions':len(builtin_functions),'builtinTypes':len(builtin_types),'operators':len(operators),'preprocessor':len(pre),'cliOptions':len(cli)},
      'categories':categories,'statementRegistry':stmt_rows,'cliOptions':cli,'docs':docs,
      'targets':{
        'native':{'verbs':['x64','bld','run'],'outputs':['.asm','.obj','.exe','.dll']},
        'javascript':{'verb':'jsw','flags':['--emit-js','--js-out','--js-runtime-out','--backend-report-json-out']},
        'wasm':{'verb':'wat','flags':['--emit-wat','--emit-wasm','--wat-out','--wasm-out','--wat2wasm','--manifest-out','--backend-report-json-out']},
        'browser':{'verb':'jsw','flags':['--emit-browser','--emit-js','--emit-wat','--emit-wasm','--html-out','--js-out','--js-runtime-out','--wat-out','--wasm-out','--manifest-out','--backend-report-json-out']},
        'quickjs':{'dll':'bin/uxjsrt.dll','build':'runtime_ext/uxjsruntime/build_uxjsrt.bat','core':'runtime/js/common/ux_runtime_core.js','provider':'runtime/js/quickjs/ux_runtime_quickjs.js'},
        'wasmRuntime':{'dll':'bin/uxwasmrt.dll','build':'runtime_ext/uxwasmrt/build_uxwasmrt.bat','validator':'tools/wabt/bin/wasm-validate.exe','compiler':'tools/wabt/bin/wat2wasm.exe'}
      }
    }
    (ext/'generated').mkdir(parents=True,exist_ok=True)
    (ext/'syntaxes').mkdir(parents=True,exist_ok=True)
    (ext/'generated/language-surface.json').write_text(json.dumps(surface,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (ext/'syntaxes/uxbasic.tmLanguage.json').write_text(json.dumps(grammar(surface),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f"PASS keywords={len(keywords)} statements={len(statements)} builtins={len(builtin_functions)} types={len(builtin_types)} operators={len(operators)} preprocessor={len(pre)} cli={len(cli)}")

if __name__=='__main__': main()
