#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, re, shutil, sys
from pathlib import Path
from datetime import datetime

def read(p: Path) -> str:
    return p.read_text(encoding='utf-8', errors='ignore') if p.exists() else ''

def write(p: Path, s: str) -> None:
    p.write_text(s, encoding='utf-8')

def insert_before(text: str, anchor: str, insert: str, changes: list[str], label: str) -> str:
    if insert.strip() in text:
        changes.append('SKIP_ALREADY:' + label)
        return text
    i = text.find(anchor)
    if i < 0:
        changes.append('MISS:' + label)
        return text
    changes.append('OK:' + label)
    return text[:i] + insert + text[i:]

def backup_file(root: Path, rel: str, backup_root: Path):
    p = root / rel
    if p.exists():
        dst = backup_root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dst)

def patch_main_bas(root: Path, changes: list[str]):
    p = root / 'main.bas'
    t = read(p)
    anchor = '#include once "cli/cli_main_bridge.fbs"'
    inc = '\n#include once "cli/cli_registry_adim41.fbs"\n#include once "cli/cli_output_contract_adim41.fbs"\n#include once "main_cli_bridge_adim41.fbs"\n#include once "main_output_contract_bridge_adim41_ext.fbs"'
    if 'cli_registry_adim41.fbs' not in t:
        if anchor in t:
            t = t.replace(anchor, anchor + inc, 1)
            changes.append('OK:main.bas ADIM41 includes')
        else:
            changes.append('MISS:main.bas cli_main_bridge anchor')
    else:
        changes.append('SKIP_ALREADY:main.bas ADIM41 includes')
    write(p, t)

def patch_main_program(root: Path, changes: list[str]):
    p = root / 'main_program_entry.fbs'
    t = read(p)
    reps = [
        ('debugMode = HasArg("--debug") Or HasArg("--ayikla")', 'debugMode = HasArg("--debug")', 'remove --ayikla'),
        ('quietMode = IIf(HasArg("--quiet") Or HasArg("--sessiz"), 1, 0)', 'quietMode = IIf(HasArg("--quiet"), 1, 0)', 'remove --sessiz'),
        ('semanticMode = HasArg("--semantic") Or HasArg("--semantik")', 'semanticMode = HasArg("--semantic")', 'remove --semantik'),
    ]
    for old, new, label in reps:
        if old in t:
            t = t.replace(old, new, 1)
            changes.append('OK:' + label)
        elif new in t:
            changes.append('SKIP_ALREADY:' + label)
        else:
            changes.append('MISS:' + label)
    write(p, t)

def patch_preprocess(root: Path, changes: list[str]):
    p = root / 'parser/lexer/lexer_preprocess.fbs'
    t = read(p)
    helper = """
' ADIM43: plain INCLUDE "file.uxbh" support before lexer.
Private Function LexerIsPlainIncludeLine43(ByRef trimmedLine As String, ByRef restOut As String) As Integer
    Dim s As String
    s = LTrim(trimmedLine)
    If UCase(Left(s, 7)) <> "INCLUDE" Then Return 0
    If Len(s) > 7 Then
        Dim ch As String
        ch = Mid(s, 8, 1)
        If ch <> " " And ch <> Chr(9) Then Return 0
    End If
    restOut = Trim(Mid(s, 8))
    If Left(restOut, 1) <> Chr(34) Then Return 0
    Return 1
End Function

"""
    if 'LexerIsPlainIncludeLine43' not in t:
        t = insert_before(t, 'Private Function LexerPreprocessSourceImplEx', helper, changes, 'plain include helper')
    else:
        changes.append('SKIP_ALREADY:plain include helper')
    hook = """
        ' ADIM43: normal BASIC INCLUDE "x.uxbh" is expanded in the pre-lexer stage.
        Dim plainIncludeRest43 As String
        If active <> 0 And LexerIsPlainIncludeLine43(trimmed, plainIncludeRest43) <> 0 Then
            If LexerHandleInclude(plainIncludeRest43, sourcePath, depth, lineNo, outputText, result) = 0 Then Exit Do
            lineNo += 1
            Continue Do
        End If

"""
    if 'plainIncludeRest43' not in t:
        t = insert_before(t, '        If Left(trimmed, 2) = "%%" Then\n', hook, changes, 'plain include hook')
    else:
        changes.append('SKIP_ALREADY:plain include hook')
    old = 'Case "FOR", "FOREACH", "ENDFOR", "NEXTMETA", "REPEAT", "UNTILMETA"'
    new = 'Case "FOR", "FOREACH", "ENDFOR", "ENDFOREACH", "NEXTMETA", "REPEAT", "ENDREPEAT", "UNTILMETA"'
    if old in t and new not in t:
        t = t.replace(old, new, 1)
        changes.append('OK:reserved ENDFOREACH/ENDREPEAT')
    elif new in t:
        changes.append('SKIP_ALREADY:reserved ENDFOREACH/ENDREPEAT')
    else:
        changes.append('MISS:reserved ENDFOREACH anchor')
    write(p, t)

def patch_type_rules(root: Path, changes: list[str]):
    p = root / 'type_binding/type_rules.fbs'
    t = read(p)
    old = '    Dim t As String = UXBStep3TypeU(rawType)\n'
    new = '''    Dim t As String = UXBStep3TypeU(rawType)
    ' ADIM43: precision suffix support, e.g. BIGF(256), BIGD(80), BALL(256)
    Dim precisionPos43 As Integer
    precisionPos43 = InStr(t, "(")
    If precisionPos43 > 1 Then t = Left(t, precisionPos43 - 1)
'''
    if 'precisionPos43' not in t and old in t:
        t = t.replace(old, new, 1)
        changes.append('OK:type_rules precision suffix strip')
    elif 'precisionPos43' in t:
        changes.append('SKIP_ALREADY:type_rules precision suffix strip')
    else:
        changes.append('MISS:type_rules precision anchor')
    write(p, t)

def patch_parser_shared(root: Path, changes: list[str]):
    p = root / 'parser/parser/parser_shared.fbs'
    t = read(p)
    old = '    t = UCase(Trim(rawTypeName))\n\n    Select Case t\n'
    new = '''    t = UCase(Trim(rawTypeName))
    ' ADIM43: parser canonical type strips precision suffix in BIGF(256)/BIGD(80)/BALL(256)
    Dim precisionPos43 As Integer
    precisionPos43 = InStr(t, "(")
    If precisionPos43 > 1 Then t = Left(t, precisionPos43 - 1)

    Select Case t
'''
    if 'parser canonical type strips precision suffix' not in t and old in t:
        t = t.replace(old, new, 1)
        changes.append('OK:parser_shared precision suffix strip')
    elif 'parser canonical type strips precision suffix' in t:
        changes.append('SKIP_ALREADY:parser_shared precision suffix strip')
    else:
        changes.append('MISS:parser_shared precision anchor')
    write(p, t)

def patch_file_io(root: Path, changes: list[str]):
    p = root / 'runtime/file_io.fbs'
    t = read(p)
    func = """
Function UxbFileInputLine(ByRef io As UxbFileRuntime, ByVal channelNumber As Integer, ByRef lineOut As String) As Integer
    lineOut = ""
    If UxbFileIsValidChannel(channelNumber) = 0 Then
        UxbFileSetError io, UXB_FILE_ERR_BAD_CHANNEL
        Return 0
    End If
    Dim idx As Integer
    idx = UxbFileFindChannel(io, channelNumber)
    If idx < 0 Then
        UxbFileSetError io, UXB_FILE_ERR_NOT_OPEN
        Return 0
    End If
    If io.channels(idx).canRead = 0 Then
        UxbFileSetError io, UXB_FILE_ERR_MODE
        Return 0
    End If
    On Error GoTo uxb_input_line_err
    Line Input #channelNumber, lineOut
    On Error GoTo 0
    UxbFileSetError io, UXB_FILE_OK
    Return 1
uxb_input_line_err:
    UxbFileSetError io, UXB_FILE_ERR_IO
    On Error GoTo 0
    Return 0
End Function

"""
    if 'Function UxbFileInputLine' not in t:
        t = insert_before(t, 'Function UxbFileGetI32', func, changes, 'UxbFileInputLine')
    else:
        changes.append('SKIP_ALREADY:UxbFileInputLine')
    write(p, t)

def patch_exec_stmt_io(root: Path, changes: list[str]):
    p = root / 'runtime/exec/exec_stmt_io_file.fbs'
    t = read(p)
    old = '''        Dim inputReadValue As Integer
        If UxbFileGetI32(es.fileIo, inputChannel, -1, 0, inputReadValue) = 0 Then
            errText = "exec: INPUT# failed " & ExecFormatFileError(es.fileIo)
            Return 0
        End If

        ExecSetVar es, ps.ast.nodes(inputFileTarget).value, inputReadValue
'''
    new = '''        ' ADIM43: INPUT# reads a line first; string variables keep text, numeric variables use ValInt.
        Dim inputReadLine43 As String
        If UxbFileInputLine(es.fileIo, inputChannel, inputReadLine43) = 0 Then
            errText = "exec: INPUT# failed " & ExecFormatFileError(es.fileIo)
            Return 0
        End If

        Dim inputTargetName43 As String
        inputTargetName43 = ps.ast.nodes(inputFileTarget).value
        If Right(inputTargetName43, 1) = "$" Then
            Dim inputStringValue43 As ExecValue
            ExecValueSetString inputStringValue43, inputReadLine43
            ExecSetVarValue es, inputTargetName43, inputStringValue43
        Else
            ExecSetVar es, inputTargetName43, ValInt(inputReadLine43)
        End If
'''
    if 'inputReadLine43' not in t:
        if old in t:
            t = t.replace(old, new, 1)
            changes.append('OK:ExecRunInputFileStmt line/string input')
        else:
            changes.append('MISS:ExecRunInputFileStmt numeric block')
    else:
        changes.append('SKIP_ALREADY:ExecRunInputFileStmt line/string input')
    write(p, t)

def patch_text_helpers(root: Path, changes: list[str]):
    p = root / 'runtime/exec/exec_eval_text_helpers.fbs'
    t = read(p)
    cases = '''
        Case "TRIM"
            Dim trimSrc43 As String
            If ExecBuiltinArgAsText(ps, es, a0, textCallName, trimSrc43, errText) = 0 Then Return 0
            textOut = Trim(trimSrc43)
            Return 1

        Case "LEFT"
            Dim leftArgc43 As Integer
            leftArgc43 = ExecChildCount(ps, a0)
            If leftArgc43 <> 2 Then
                errText = "exec: LEFT expects 2 arguments"
                Return 0
            End If
            Dim leftSrc43 As String
            If ExecEvalNodeAsText(ps, es, ExecChildAt(ps, a0, 0), leftSrc43, errText) = 0 Then Return 0
            Dim leftLen43 As Integer
            leftLen43 = ExecEvalNode(ps, es, ExecChildAt(ps, a0, 1), errText)
            If errText <> "" Then Return 0
            If leftLen43 < 0 Then leftLen43 = 0
            textOut = Left(leftSrc43, leftLen43)
            Return 1

        Case "RIGHT"
            Dim rightArgc43 As Integer
            rightArgc43 = ExecChildCount(ps, a0)
            If rightArgc43 <> 2 Then
                errText = "exec: RIGHT expects 2 arguments"
                Return 0
            End If
            Dim rightSrc43 As String
            If ExecEvalNodeAsText(ps, es, ExecChildAt(ps, a0, 0), rightSrc43, errText) = 0 Then Return 0
            Dim rightLen43 As Integer
            rightLen43 = ExecEvalNode(ps, es, ExecChildAt(ps, a0, 1), errText)
            If errText <> "" Then Return 0
            If rightLen43 < 0 Then rightLen43 = 0
            textOut = Right(rightSrc43, rightLen43)
            Return 1

        Case "INSTR"
            Dim instrArgc43 As Integer
            instrArgc43 = ExecChildCount(ps, a0)
            If instrArgc43 < 2 Or instrArgc43 > 3 Then
                errText = "exec: INSTR expects 2 or 3 arguments"
                Return 0
            End If
            Dim instrStart43 As Integer
            Dim instrHay43 As String
            Dim instrNeedle43 As String
            If instrArgc43 = 2 Then
                instrStart43 = 1
                If ExecEvalNodeAsText(ps, es, ExecChildAt(ps, a0, 0), instrHay43, errText) = 0 Then Return 0
                If ExecEvalNodeAsText(ps, es, ExecChildAt(ps, a0, 1), instrNeedle43, errText) = 0 Then Return 0
            Else
                instrStart43 = ExecEvalNode(ps, es, ExecChildAt(ps, a0, 0), errText)
                If errText <> "" Then Return 0
                If ExecEvalNodeAsText(ps, es, ExecChildAt(ps, a0, 1), instrHay43, errText) = 0 Then Return 0
                If ExecEvalNodeAsText(ps, es, ExecChildAt(ps, a0, 2), instrNeedle43, errText) = 0 Then Return 0
            End If
            textOut = LTrim(Str(InStr(instrStart43, instrHay43, instrNeedle43)))
            Return 1

'''
    if 'Case "LEFT"' not in t:
        t = t.replace('        Case "MID"\n', cases + '        Case "MID"\n', 1)
        changes.append('OK:text helper LEFT/RIGHT/TRIM/INSTR cases')
    else:
        changes.append('SKIP_ALREADY:text helper LEFT/RIGHT/TRIM/INSTR cases')
    write(p, t)

def patch_biginit(root: Path, changes: list[str]):
    p = root / 'type_binding/type_infer_expr.fbs'
    t = read(p)
    helper = """
Private Function UXBStep3BigInitReturnType43(ByRef ps As ParseState, ByVal callNodeIdx As Integer, ByRef typeOut As String, ByRef errText As String) As Integer
    Dim kindNode43 As Integer
    kindNode43 = ps.ast.nodes(callNodeIdx).firstChild
    If kindNode43 = -1 Then
        errText = "type: BIGINIT kind missing"
        Return 0
    End If

    Dim kindText43 As String
    kindText43 = UCase(Trim(ps.ast.nodes(kindNode43).value))
    If kindText43 = "" Then kindText43 = UCase(Trim(ps.ast.nodes(kindNode43).symbolName))

    Select Case kindText43
    Case "BIGF", "BIGFLOAT"
        typeOut = TYPE_BIGFLOAT
    Case "BIGD", "BIGDECIMAL"
        typeOut = TYPE_BIGD
    Case "BALL"
        typeOut = TYPE_BALL
    Case "BIGI", "BIGINT", "BIG_INTEGER"
        typeOut = TYPE_BIGINT
    Case Else
        errText = "type: BIGINIT unknown kind " & kindText43
        Return 0
    End Select

    errText = ""
    Return 1
End Function

"""
    if 'UXBStep3BigInitReturnType43' not in t:
        t = insert_before(t, 'Private Function UXBStep3InferIdentType', helper, changes, 'BIGINIT helper')
    else:
        changes.append('SKIP_ALREADY:BIGINIT helper')
    old = '''        If UXBStep3BuiltinReturnType(callName, typeOut) <> 0 Then
            errText = ""
            Return 1
        End If
'''
    new = '''        If UCase(Trim(callName)) = "BIGINIT" Then
            Return UXBStep3BigInitReturnType43(ps, nodeIdx, typeOut, errText)
        End If

        If UXBStep3BuiltinReturnType(callName, typeOut) <> 0 Then
            errText = ""
            Return 1
        End If
'''
    if 'UCase(Trim(callName)) = "BIGINIT"' not in t:
        if old in t:
            t = t.replace(old, new, 1)
            changes.append('OK:BIGINIT call inference')
        else:
            changes.append('MISS:BIGINIT call inference anchor')
    else:
        changes.append('SKIP_ALREADY:BIGINIT call inference')
    write(p, t)

def scan_wrong(root: Path):
    bad = []
    for kw in ['THREAT','PARALLEL','SIHIRLIMETOT']:
        rx = re.compile(r'\\b' + re.escape(kw) + r'\\b', re.I)
        for p in root.rglob('*'):
            if p.is_file() and p.suffix.lower() in ['.fbs','.bas','.bi'] and rx.search(read(p)):
                bad.append(f'{kw}:{p.relative_to(root)}')
    return bad

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default='.')
    args = ap.parse_args()
    root = Path(args.repo).resolve()
    if (root / 'src').exists() and (root / 'src/main.bas').exists():
        root = root / 'src'
    if not (root / 'main.bas').exists():
        print('ERROR: src root not found', file=sys.stderr)
        return 2
    backup_root = root.parent / '_retired' / 'backups' / ('adim43_src30_05_5_' + datetime.now().strftime('%Y%m%d_%H%M%S'))
    for rel in ['main.bas','main_program_entry.fbs','parser/lexer/lexer_preprocess.fbs','runtime/file_io.fbs','runtime/exec/exec_stmt_io_file.fbs','runtime/exec/exec_eval_text_helpers.fbs','type_binding/type_rules.fbs','parser/parser/parser_shared.fbs','type_binding/type_infer_expr.fbs']:
        p = root / rel
        if p.exists():
            dst = backup_root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dst)
    changes = ['BACKUP:' + str(backup_root)]
    patch_main_bas(root, changes)
    patch_main_program(root, changes)
    patch_preprocess(root, changes)
    patch_type_rules(root, changes)
    patch_parser_shared(root, changes)
    patch_file_io(root, changes)
    patch_exec_stmt_io(root, changes)
    patch_text_helpers(root, changes)
    patch_biginit(root, changes)
    bad = scan_wrong(root)
    changes.append('WARN_WRONG_KEYWORDS:' + ';'.join(bad) if bad else 'OK:wrong keywords absent')
    report_dir = root.parent / 'reports/control/current'
    report_dir.mkdir(parents=True, exist_ok=True)
    report = {'schema':'uxb-adim43-src30-05-5-apply-1','ok': not any(x.startswith('MISS:') for x in changes),'changes': changes,'manual_followup_required':['%%FOREACH/%%ENDFOREACH gerçek block expansion motoru','Raw JS/WAT/HTML/CSS payload capture','ADIM36 negative gate fail-close runner','Array lvalue backend/MIR lowering tam zinciri','Recursive type inference tam kapsam','BIGI GMP/DLL runtime gerçek motoru']}
    (report_dir / 'adim43_apply_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report['ok'] else 1
if __name__ == '__main__':
    raise SystemExit(main())
