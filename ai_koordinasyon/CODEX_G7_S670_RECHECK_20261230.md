# G7 / S-670 güncel yeniden ölçüm (2026-12-30)

## Sonuç

Önceki Claude notunda bildirilen S-670 gerilemesi güncel canlı kaynak ve
`bin/uxb.exe` ile yeniden ölçüldü. Resmi kapanış koşucusu:

```powershell
$env:UXB_NATIVE_RUNTIME_DIR=(Resolve-Path 'native/uxb_runtime/build').Path
pwsh -NoProfile -ExecutionPolicy Bypass -File tests/kv_kapanis/run_kv_kapanis_tests.ps1 `
  -Uxb (Resolve-Path 'bin/uxb.exe').Path -Kok tests/kv_kapanis `
  -Programlar s670_dongu_kontrol_if_icinde -Motorlar MIR,x64,JS,WASM -Paralel 1
```

Sonuç: **4/4 PASS** — MIR, x64, JS ve WASM.

Program çıktısı bütün motorlarda aynı kontrol dizisini üretti:
`1, 3, 4, 10, 20, 101, 201, 1001, 1002, 1003, 2001, 2002`.

## Kapsam ve sınır

`preprocess_engine.fbs` içindeki mevcut kontrol sinyali düzeltmesi, açık
`%%IFN ... %%ENDIF` çerçevesi varken `%%BREAK`/`%%CONTINUE` ile turun erken
kesilmesini önlüyor. Bu not kaynak değişikliği yapmıyor; mevcut düzeltmenin
güncel derleyicide kanıtıdır. S-670'in SORUN_TAKIP kaydı bu kanıtla birlikte
Claude/Mete tarafından kapanışa alınmalıdır; Codex SORUN_TAKIP'i doğrudan
değiştirmedi.
