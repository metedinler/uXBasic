' S-456 Codex-owned unit: legacy diagnostic inference must use explicit
' word boundaries and precedence, not substring matches.
#include once "../../src/common/error_system_adim45.fbs"

UXBErrorSystemConfigure45 "", "en", "", 0

Dim castJson As String
castJson = UXBErrorLegacyJson45("error", "assignment requires explicit cast TYPE_OBJECT to TYPE_STRING")
If InStr(castJson, """code"": ""E.0310""") = 0 Or InStr(castJson, """layer"": ""Type""") = 0 Then
    Print "FAIL S-456 cast classified as Type"
    End 1
End If

Dim runtimeJson As String
runtimeJson = UXBErrorLegacyJson45("error", "AST interpreter failed: array index out of bounds")
If InStr(runtimeJson, """code"": ""E.0410""") = 0 Or InStr(runtimeJson, """layer"": ""Interpreter""") = 0 Then
    Print "FAIL S-456 interpreter precedence"
    End 1
End If

Dim parserPathJson As String
parserPathJson = UXBErrorLegacyJson45("error", "parser: unexpected token near C:\\work\\meta\\out")
If InStr(parserPathJson, """code"": ""E.0200""") = 0 Or InStr(parserPathJson, """layer"": ""Parser""") = 0 Then
    Print "FAIL S-456 path marker changed parser layer"
    End 1
End If

Dim mixedPathJson As String
mixedPathJson = UXBErrorLegacyJson45("error", "parse failed near C:\\work\\preprocess\\lexer\\mir\\out")
If InStr(mixedPathJson, """code"": ""E.0200""") = 0 Or InStr(mixedPathJson, """layer"": ""Parser""") = 0 Then
    Print "FAIL S-456 path token leakage"
    End 1
End If

Print "PASS S-456 error inference"

