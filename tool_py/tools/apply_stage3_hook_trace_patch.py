#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uXBasiC Stage-3 Hook / Trace patcher.

Safe properties:
- Idempotent: does not duplicate already-applied blocks.
- Creates .stage3bak backups before modifying each file.
- Uses exact anchors from the supplied uxb.zip code reality.
"""
from __future__ import annotations

from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def write_text(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="")


def backup(path: Path) -> None:
    bak = path.with_suffix(path.suffix + ".stage3bak")
    if not bak.exists():
        shutil.copy2(path, bak)


def replace_once(text: str, old: str, new: str, label: str) -> str:
    if old not in text:
        raise RuntimeError(f"Anchor not found for {label}")
    return text.replace(old, new, 1)


def insert_after(text: str, anchor: str, insert: str, marker: str, label: str) -> str:
    if marker in text:
        return text
    if anchor not in text:
        raise RuntimeError(f"Anchor not found for {label}")
    return text.replace(anchor, anchor + insert, 1)


def patch_main_bas() -> None:
    path = ROOT / "src" / "main.bas"
    text = read_text(path)
    backup(path)

    text = insert_after(
        text,
        '#include once "runtime/diagnostics.fbs"\n',
        '#include once "runtime/hook_trace.fbs"\n',
        'runtime/hook_trace.fbs',
        'main.bas hook_trace include',
    )

    # Make source path resolver understand value-taking trace/log options.
    # The original file already parses --log-out/--debug-log-out, but IsValueArgKey
    # did not classify them as value args. This keeps trace invocations from being
    # mistaken for the source file.
    value_anchor = '    If k = "--validate-all-report-json-out" Then Return 1\n'
    value_insert = (
        '    If k = "--log-out" Then Return 1\n'
        '    If k = "--debug-log-out" Then Return 1\n'
        '    If k = "--session-live-json-out" Then Return 1\n'
        '    If k = "--layer-timing-json-out" Then Return 1\n'
    )
    if '--session-live-json-out' not in text[text.find('Private Function IsValueArgKey'):text.find('Private Function IsOptionLike')]:
        text = insert_after(text, value_anchor, value_insert, '--session-live-json-out', 'main.bas value args')

    write_text(path, text)


def patch_main_entry() -> None:
    path = ROOT / "src" / "main_program_entry.fbs"
    text = read_text(path)
    backup(path)

    text = insert_after(
        text,
        'Dim As String validateAllReportJsonOutPath\n',
        (
            "' Stage-3 Hook / Trace outputs\n"
            'Dim As Integer hookTraceMode\n'
            'Dim As String sessionLiveJsonOutPath\n'
            'Dim As String layerTimingJsonOutPath\n'
        ),
        'sessionLiveJsonOutPath',
        'trace var declarations',
    )

    text = insert_after(
        text,
        'GetArgValue("--debug-log-out", debugLogOutPath)\n',
        (
            '\n'
            "' Stage-3 Hook / Trace CLI\n"
            'sessionLiveJsonOutPath = "dist\\session.live.json"\n'
            'layerTimingJsonOutPath = "dist\\layer_timing.json"\n'
            'GetArgValue("--session-live-json-out", sessionLiveJsonOutPath)\n'
            'GetArgValue("--layer-timing-json-out", layerTimingJsonOutPath)\n'
            'hookTraceMode = IIf(HasArg("--hook-trace") Or HasArg("--trace-json") Or Trim(sessionLiveJsonOutPath) <> "dist\\session.live.json" Or Trim(layerTimingJsonOutPath) <> "dist\\layer_timing.json", 1, 0)\n'
        ),
        'Stage-3 Hook / Trace CLI',
        'trace CLI parse',
    )

    text = insert_after(
        text,
        'UxbInfo "uXBasic calistirildi"\n',
        (
            'UxbTraceInit sessionLiveJsonOutPath, layerTimingJsonOutPath, hookTraceMode, "main"\n'
            'UxbTraceMark "SESSION", "START", "uXBasic calistirildi"\n'
        ),
        'UxbTraceInit sessionLiveJsonOutPath',
        'trace init',
    )

    text = insert_after(
        text,
        'If TryGetSourcePath(sourcePath, sourceArgErr) = 0 Then\n'
        '    UxbError LocalizeErrorMessage(sourceArgErr)\n'
        '    End 2\n'
        'End If\n',
        'UxbTraceSetSource sourcePath\n',
        'UxbTraceSetSource sourcePath',
        'trace source set',
    )

    old_load = (
        'If LoadTextFile(sourcePath, sourceText) = 0 Then\n'
        '    UxbError "Kaynak dosya okunamadi: " & sourcePath\n'
        '    End 2\n'
        'End If\n'
    )
    new_load = (
        'UxbTraceBegin "SOURCE_LOAD", sourcePath\n'
        'If LoadTextFile(sourcePath, sourceText) = 0 Then\n'
        '    UxbTraceEnd "SOURCE_LOAD", "FAIL", "Kaynak dosya okunamadi: " & sourcePath\n'
        '    UxbError "Kaynak dosya okunamadi: " & sourcePath\n'
        '    End 2\n'
        'End If\n'
        'UxbTraceMetric "SOURCE_LOAD", "source_length", LTrim(Str(Len(sourceText)))\n'
        'UxbTraceEnd "SOURCE_LOAD", "OK", "source loaded"\n'
    )
    if 'UxbTraceBegin "SOURCE_LOAD"' not in text:
        text = replace_once(text, old_load, new_load, 'source load trace')

    old_extract_fail = (
        '    If ExtractInnerSource(sourceText, extracted) = 0 Then\n'
        '        UxbError "--extract-src: harness icinden src bulunamadi veya cikartilamadi"\n'
        '        End 2\n'
        '    End If\n'
    )
    new_extract_fail = (
        '    UxbTraceBegin "EXTRACT_SRC", sourcePath\n'
        '    If ExtractInnerSource(sourceText, extracted) = 0 Then\n'
        '        UxbTraceEnd "EXTRACT_SRC", "FAIL", "harness icinden src bulunamadi"\n'
        '        UxbError "--extract-src: harness icinden src bulunamadi veya cikartilamadi"\n'
        '        End 2\n'
        '    End If\n'
    )
    if 'UxbTraceBegin "EXTRACT_SRC"' not in text:
        text = replace_once(text, old_extract_fail, new_extract_fail, 'extract trace begin')

    text = insert_after(
        text,
        '    sourceText = extracted\n',
        '    UxbTraceMetric "EXTRACT_SRC", "extracted_length", LTrim(Str(Len(sourceText)))\n    UxbTraceEnd "EXTRACT_SRC", "OK", "inner source extracted"\n',
        'inner source extracted',
        'extract trace end',
    )

    old_lexer = (
        'Dim As LexerState st\n'
        'LexerInit st, sourceText, sourcePath\n'
    )
    new_lexer = (
        'Dim As LexerState st\n'
        'UxbTraceBegin "LEXER", sourcePath\n'
        'LexerInit st, sourceText, sourcePath\n'
        'UxbTraceMetric "LEXER", "token_count", LTrim(Str(st.tokens.count))\n'
        'UxbTraceEnd "LEXER", "OK", "tokens=" & LTrim(Str(st.tokens.count))\n'
    )
    if 'UxbTraceBegin "LEXER"' not in text:
        text = replace_once(text, old_lexer, new_lexer, 'lexer trace')

    old_parser = (
        'Dim As ParseState ps\n'
        'ParserInit ps, st\n'
        'ps.parseDebug = debugMode\n\n'
        'Dim parseOk As Integer\n'
        'parseOk = ParseProgram(ps)\n'
        'If debugMode Then UxbDebug "parse ok=" & Str(parseOk)\n'
    )
    new_parser = (
        'Dim As ParseState ps\n'
        'UxbTraceBegin "PARSER", sourcePath\n'
        'ParserInit ps, st\n'
        'ps.parseDebug = debugMode\n\n'
        'Dim parseOk As Integer\n'
        'parseOk = ParseProgram(ps)\n'
        'If parseOk <> 0 Then\n'
        '    UxbTraceMetric "PARSER", "ast_node_count", LTrim(Str(ps.ast.count))\n'
        '    UxbTraceEnd "PARSER", "OK", "ast_nodes=" & LTrim(Str(ps.ast.count))\n'
        'End If\n'
        'If debugMode Then UxbDebug "parse ok=" & Str(parseOk)\n'
    )
    if 'UxbTraceBegin "PARSER"' not in text:
        text = replace_once(text, old_parser, new_parser, 'parser trace')

    text = insert_after(
        text,
        'If parseOk = 0 Then\n',
        '    UxbTraceEnd "PARSER", "FAIL", ps.lastError\n',
        'UxbTraceEnd "PARSER", "FAIL"',
        'parser failure trace',
    )

    old_sem = (
        'If runSemanticPass <> 0 Then\n'
        '    Dim semanticErr As String\n'
        '    If SemanticAnalyze(ps, semanticErr) = 0 Then\n'
        '        UxbError "Anlamsal analiz basarisiz: " & LocalizeErrorMessage(semanticErr)\n'
        '        End 1\n'
        '    End If\n\n'
        '    Dim hirSemanticErr As String\n'
        '    If HIRSemanticAnalyze(ps, hirSemanticErr) = 0 Then\n'
        '        UxbError "HIR semantik analiz basarisiz: " & LocalizeErrorMessage(hirSemanticErr)\n'
        '        End 1\n'
        '    End If\n'
        'End If\n'
    )
    new_sem = (
        'If runSemanticPass <> 0 Then\n'
        '    UxbTraceBegin "SEMANTIC", "SemanticAnalyze + HIRSemanticAnalyze"\n'
        '    Dim semanticErr As String\n'
        '    If SemanticAnalyze(ps, semanticErr) = 0 Then\n'
        '        UxbTraceEnd "SEMANTIC", "FAIL", semanticErr\n'
        '        UxbError "Anlamsal analiz basarisiz: " & LocalizeErrorMessage(semanticErr)\n'
        '        End 1\n'
        '    End If\n\n'
        '    Dim hirSemanticErr As String\n'
        '    If HIRSemanticAnalyze(ps, hirSemanticErr) = 0 Then\n'
        '        UxbTraceEnd "SEMANTIC", "FAIL", hirSemanticErr\n'
        '        UxbError "HIR semantik analiz basarisiz: " & LocalizeErrorMessage(hirSemanticErr)\n'
        '        End 1\n'
        '    End If\n'
        '    UxbTraceEnd "SEMANTIC", "OK", "semantic pass complete"\n'
        'End If\n'
    )
    if 'UxbTraceBegin "SEMANTIC"' not in text:
        text = replace_once(text, old_sem, new_sem, 'semantic trace')

    # Artifact outputs: add output events after successful writes.
    text = insert_after(
        text,
        '        If debugMode Then UxbInfo "AST JSON yazildi: " & astJsonOutPath\n',
        '        UxbTraceOutput "AST_JSON", "ast_json", astJsonOutPath\n',
        'UxbTraceOutput "AST_JSON"',
        'AST JSON output trace',
    )
    text = insert_after(
        text,
        '        UxbInfo "IR/MIR/HIR envanter JSON yazildi: " & inventoryJsonOutPath\n'
        '    End If\n',
        '    UxbTraceOutput "HIR_JSON", "inventory_json", inventoryJsonOutPath\n',
        'UxbTraceOutput "HIR_JSON"',
        'HIR JSON output trace',
    )
    text = insert_after(
        text,
        'If Trim(mirOpcodesJsonOutPath) <> "" Then\n'
        '    Dim mirOpsErr As String\n',
        '    UxbTraceBegin "MIR_SURFACE_JSON", mirOpcodesJsonOutPath\n',
        'UxbTraceBegin "MIR_SURFACE_JSON"',
        'MIR surface begin',
    )
    text = insert_after(
        text,
        '    If MIRWriteOpcodeSurfaceJson(mirOpcodesJsonOutPath, mirOpsErr) = 0 Then\n'
        '        UxbError "MIR opcode JSON cikti yazimi basarisiz: " & LocalizeErrorMessage(mirOpsErr)\n'
        '        End 9\n'
        '    End If\n',
        '    UxbTraceOutput "MIR_SURFACE_JSON", "mir_opcodes_json", mirOpcodesJsonOutPath\n    UxbTraceEnd "MIR_SURFACE_JSON", "OK", "opcode surface json written"\n',
        'opcode surface json written',
        'MIR surface end',
    )
    text = insert_after(
        text,
        'If Trim(pipelineJsonOutPath) <> "" Then\n'
        '    Dim pipelineErr As String\n',
        '    UxbTraceBegin "MIR_PIPELINE_JSON", pipelineJsonOutPath\n',
        'UxbTraceBegin "MIR_PIPELINE_JSON"',
        'MIR pipeline begin',
    )
    text = insert_after(
        text,
        '    If MIRWritePipelineFlowJson(pipelineJsonOutPath, pipelineErr) = 0 Then\n'
        '        UxbError "Pipeline JSON cikti yazimi basarisiz: " & LocalizeErrorMessage(pipelineErr)\n'
        '        End 10\n'
        '    End If\n',
        '    UxbTraceOutput "MIR_PIPELINE_JSON", "pipeline_json", pipelineJsonOutPath\n    UxbTraceEnd "MIR_PIPELINE_JSON", "OK", "pipeline json written"\n',
        'pipeline json written',
        'MIR pipeline end',
    )

    if 'UxbTraceBegin "MIR_BUILD"' not in text:
        text = insert_after(
            text,
            'If needMirModule <> 0 Then\n',
            '    UxbTraceBegin "MIR_BUILD", "MIRBuildModuleFromAST + MIROptimizeModule"\n',
            'UxbTraceBegin "MIR_BUILD"',
            'MIR build begin',
        )
        text = insert_after(
            text,
            '        UxbError "MIR build basarisiz: " & LocalizeErrorMessage(mirBuildErr)\n',
            '        UxbTraceEnd "MIR_BUILD", "FAIL", mirBuildErr\n',
            'UxbTraceEnd "MIR_BUILD", "FAIL", mirBuildErr',
            'MIR build fail trace',
        )
        text = insert_after(
            text,
            '        UxbError "MIR optimize basarisiz: " & LocalizeErrorMessage(mirOptErr)\n',
            '        UxbTraceEnd "MIR_BUILD", "FAIL", mirOptErr\n',
            'UxbTraceEnd "MIR_BUILD", "FAIL", mirOptErr',
            'MIR optimize fail trace',
        )
        text = insert_after(
            text,
            '    mirModuleReady = 1\n',
            '    UxbTraceEnd "MIR_BUILD", "OK", "mir module ready"\n',
            'UxbTraceEnd "MIR_BUILD", "OK", "mir module ready"',
            'MIR build ok trace',
        )

    write_text(path, text)


def patch_part2() -> None:
    path = ROOT / "src" / "main_program_entry_part2.fbs"
    text = read_text(path)
    backup(path)

    old_exec = 'If execMemMode Then\n'
    if 'UxbTraceBegin "EXECMEM"' not in text:
        text = text.replace(old_exec, 'If execMemMode Then\n    UxbTraceBegin "EXECMEM", interpreterBackend\n', 1)
    text = insert_after(
        text,
        '        If MIRRunModule(mirModule, mirResult, mirRunErr) = 0 Then\n'
        '            UxbError "MIR interpreter basarisiz: " & LocalizeErrorMessage(mirRunErr)\n'
        '            End 13\n'
        '        End If\n',
        '        UxbTraceMetric "EXECMEM", "mir_result_type", mirResult.valueType\n',
        'mir_result_type',
        'MIR exec metric',
    )
    text = insert_after(
        text,
        '            UxbError "MIR interpreter basarisiz: " & LocalizeErrorMessage(mirRunErr)\n',
        '            UxbTraceEnd "EXECMEM", "FAIL", mirRunErr\n',
        'UxbTraceEnd "EXECMEM", "FAIL", mirRunErr',
        'MIR exec fail trace',
    )
    text = insert_after(
        text,
        '        If ExecRunMemoryProgram(ps, execErr) = 0 Then\n'
        '            UxbError "Bellek yurutme basarisiz: " & LocalizeErrorMessage(execErr)\n'
        '            End 5\n'
        '        End If\n',
        '        UxbTraceMetric "EXECMEM", "ast_runtime", "complete"\n',
        'ast_runtime", "complete"',
        'AST exec metric',
    )
    text = insert_after(
        text,
        '            UxbError "Bellek yurutme basarisiz: " & LocalizeErrorMessage(execErr)\n',
        '            UxbTraceEnd "EXECMEM", "FAIL", execErr\n',
        'UxbTraceEnd "EXECMEM", "FAIL", execErr',
        'AST exec fail trace',
    )
    text = insert_after(
        text,
        '    UxbInfo "Bellek yurutme basarili"\n',
        '    UxbTraceEnd "EXECMEM", "OK", "memory execution complete"\n',
        'memory execution complete',
        'exec end trace',
    )

    if 'UxbTraceBegin "INTEROP"' not in text:
        text = text.replace('If interopMode Then\n', 'If interopMode Then\n    UxbTraceBegin "INTEROP", "interop artifacts"\n', 1)
    text = insert_after(text, '    If debugMode Then\n        UxbInfo "Interop include sayisi: " & Str(manifest.includeCount)\n        UxbInfo "Interop import sayisi: " & Str(manifest.importCount)\n    End If\n', '    UxbTraceOutput "INTEROP", "interop_dir", "dist\\interop"\n    UxbTraceEnd "INTEROP", "OK", "interop artifacts emitted"\n', 'interop artifacts emitted', 'interop end trace')

    if 'UxbTraceBegin "X64_EMIT"' not in text:
        text = text.replace('If x64EmitMode Then\n', 'If x64EmitMode Then\n    UxbTraceBegin "X64_EMIT", x64OutPath\n', 1)
    text = insert_after(text, '        UxbError "x64 NASM codegen basarisiz: " & LocalizeErrorMessage(codegenErr)\n', '        UxbTraceEnd "X64_EMIT", "FAIL", codegenErr\n', 'UxbTraceEnd "X64_EMIT", "FAIL"', 'x64 emit fail trace')
    text = insert_after(text, '        UxbError "x64 NASM cikti dosyasi yazilamadi: " & x64OutPath\n', '        UxbTraceEnd "X64_EMIT", "FAIL", "write failed: " & x64OutPath\n', 'write failed: " & x64OutPath', 'x64 emit write fail trace')
    text = insert_after(text, '        UxbInfo "x64 NASM cikti yazildi: " & x64OutPath\n    End If\n', '    UxbTraceOutput "X64_EMIT", "asm", x64OutPath\n    UxbTraceEnd "X64_EMIT", "OK", "asm emitted"\n', 'asm emitted', 'x64 emit end trace')

    if 'UxbTraceBegin "X64_CODEGEN"' not in text:
        text = text.replace('If codegenMode Then\n', 'If codegenMode Then\n    UxbTraceBegin "X64_CODEGEN", "dist\\\\uxb_output.asm"\n', 1)
    text = insert_after(text, '        UxbError "x64 codegen basarisiz: " & LocalizeErrorMessage(codegenAsmErr)\n', '        UxbTraceEnd "X64_CODEGEN", "FAIL", codegenAsmErr\n', 'UxbTraceEnd "X64_CODEGEN", "FAIL"', 'codegen fail trace')
    text = insert_after(text, '        UxbError "x64 codegen cikti dosyasi yazilamadi: dist\\\\uxb_output.asm"\n', '        UxbTraceEnd "X64_CODEGEN", "FAIL", "write failed: dist\\\\uxb_output.asm"\n', 'write failed: dist\\\\uxb_output.asm', 'codegen write fail trace')
    text = insert_after(text, '    UxbInfo "x64 codegen cikti yazildi: dist\\\\uxb_output.asm"\n', '    UxbTraceOutput "X64_CODEGEN", "asm", "dist\\\\uxb_output.asm"\n    UxbTraceEnd "X64_CODEGEN", "OK", "codegen asm emitted"\n', 'codegen asm emitted', 'codegen end trace')

    if 'UxbTraceBegin "X64_BUILD"' not in text:
        text = text.replace('If x64BuildMode Then\n', 'If x64BuildMode Then\n    UxbTraceBegin "X64_BUILD", x64BuildOutPath\n', 1)
    text = insert_after(text, '        UxbError "x64 build basarisiz: " & LocalizeErrorMessage(x64BuildErr)\n', '        UxbTraceEnd "X64_BUILD", "FAIL", x64BuildErr\n', 'UxbTraceEnd "X64_BUILD", "FAIL"', 'build fail trace')
    text = insert_after(text, '    UxbInfo "x64 build tamamlandi: " & x64BuildOutPath & "\\program.exe"\n', '    UxbTraceOutput "X64_BUILD", "exe", x64BuildOutPath & "\\program.exe"\n    UxbTraceEnd "X64_BUILD", "OK", "x64 build complete"\n', 'x64 build complete', 'build end trace')

    if 'UxbTraceBegin "RUN_REPORT"' not in text:
        text = text.replace('If Trim(runReportJsonOutPath) <> "" Then\n', 'If Trim(runReportJsonOutPath) <> "" Then\n    UxbTraceBegin "RUN_REPORT", runReportJsonOutPath\n', 1)
    text = insert_after(text, '        UxbError "Calisma raporu JSON yazilamadi: " & runReportJsonOutPath\n', '        UxbTraceEnd "RUN_REPORT", "FAIL", "write failed: " & runReportJsonOutPath\n', 'RUN_REPORT", "FAIL"', 'run report fail trace')
    text = insert_after(text, '    End If\nEnd If\n\nEnd 0\n', '    UxbTraceOutput "RUN_REPORT", "artifact_report", runReportJsonOutPath\n    UxbTraceEnd "RUN_REPORT", "OK", "run report json written"\nEnd If\n\nUxbTraceFinish 0\nEnd 0\n', 'UxbTraceFinish 0', 'final trace finish')

    write_text(path, text)


def main() -> int:
    required = [
        ROOT / "src" / "main.bas",
        ROOT / "src" / "main_program_entry.fbs",
        ROOT / "src" / "main_program_entry_part2.fbs",
        ROOT / "src" / "runtime" / "hook_trace.fbs",
    ]
    missing = [str(p) for p in required if not p.exists()]
    if missing:
        print("Eksik dosya/klasor:")
        for m in missing:
            print("  -", m)
        return 1

    patch_main_bas()
    patch_main_entry()
    patch_part2()

    print("Stage-3 Hook / Trace patch uygulandi.")
    print("Yedekler: *.stage3bak")
    print("Yeni CLI: --hook-trace --session-live-json-out dist\\session.live.json --layer-timing-json-out dist\\layer_timing.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
