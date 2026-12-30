# src/main_program_entry.fbs CLI init snippet

`UxbInit` satırından hemen sonra ekle:

```freebasic
Dim As String cliErrText
If UXBCliInitFromCommandLine(cliErrText) = 0 Then
    UxbError cliErrText
    End 20
End If

If UXBCliIsHelpRequested() <> 0 Then
    UXBCliPrintHelp
    End 0
End If

If UXBCliIsVersionRequested() <> 0 Then
    UXBCliPrintVersion
    End 0
End If

If UXBCliWriteStartupReports(cliErrText) = 0 Then
    UxbError cliErrText
    End 20
End If
```
