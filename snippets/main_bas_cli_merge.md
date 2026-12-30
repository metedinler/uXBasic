# src/main.bas CLI merge snippet

Include bloğuna:

```freebasic
#include once "cli/cli_args.fbs"
#include once "cli/cli_response_file.fbs"
#include once "cli/cli_verb_dispatch.fbs"
#include once "cli/cli_help.fbs"
#include once "cli/cli_json_report.fbs"
#include once "cli/cli_route_matrix.fbs"
#include once "cli/cli_main_bridge.fbs"
```

`HasArg` başına:

```freebasic
    If UXBCliBridgeReady() <> 0 Then
        If UXBCliCompatHasArg(keyText) <> 0 Then Return 1
    End If
```

`GetArgValue` başına:

```freebasic
    If UXBCliBridgeReady() <> 0 Then
        If UXBCliCompatGetArgValue(keyText, valueOut) <> 0 Then Return 1
    End If
```
