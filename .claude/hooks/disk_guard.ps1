# PreToolUse (PowerShell): derleme / test / harita komutlarindan once C: bos alani < 1 GB ise durdurur.
# (2026-09-24'te test ciktisi ve harita yazimi diski doldurmustu: "No space left".)
$ErrorActionPreference = 'Stop'
try { $payload = [Console]::In.ReadToEnd() | ConvertFrom-Json } catch { exit 0 }
$cmd = [string]$payload.tool_input.command
if ([string]::IsNullOrWhiteSpace($cmd)) { exit 0 }

$heavy = '(?i)(run_all_model_tests|run_\w+_tests\.ps1|uxb_regression\.ps1|uxb_build\.ps1|uxb_run3\.ps1|fbc64|\bbld\b|build_all\.bat|uxb_map_system|uxb_purpose_fill|uxb_ajan_paketi|x86_64-w64-mingw32-gcc|nasm)'
if ($cmd -notmatch $heavy) { exit 0 }

$freeGb = [math]::Round((Get-PSDrive C).Free / 1GB, 2)
if ($freeGb -lt 1.0) {
    [Console]::Error.WriteLine("ENGEL (disk_guard): C: surucusunde yalniz $freeGb GB bos. Derleme/test/harita diski doldurabilir. " +
        "Once yer ac: onceki gunlerin build\<tarih-saat> calisma klasorleri silinebilir (Mete izni 2026-09-20); raporlar icin Mete'ye sor.")
    exit 2
}
exit 0
