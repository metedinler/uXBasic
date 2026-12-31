' S-456 Codex-owned negative matrix: legacy inference uses whole words.
#include once "../../src/common/error_system_adim45.fbs"

UXBErrorSystemConfigure45 "", "en", "", 0

Dim j As String
j = UXBErrorLegacyJson45("error", "adjustment completed")
If InStr(j, """layer"": ""JS""") <> 0 Then End 1

Dim t As String
t = UXBErrorLegacyJson45("error", "typeface adjustment completed")
If InStr(t, """layer"": ""Type""") <> 0 Then End 2

Dim r As String
r = UXBErrorLegacyJson45("error", "runtimeX marker")
If InStr(r, """layer"": ""Interpreter""") <> 0 Then End 3

Dim g As String
g = UXBErrorLegacyJson45("error", "testing marker")
If InStr(g, """layer"": ""Test""") <> 0 Then End 4

Dim p As String
p = UXBErrorLegacyJson45("error", "preprocessX marker")
If InStr(p, """layer"": ""Preprocessor""") <> 0 Then End 5

Print "PASS S-456 legacy word boundaries"
