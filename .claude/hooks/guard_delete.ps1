# PreToolUse (PowerShell): proje GIT'SIZ -- silinen dosya geri gelmez. Kalici silme komutu yalniz gecici
# alanlarda (TEMP, Claude scratchpad, build\<tarih-saat> calisma klasorleri) serbest; baska yerde engellenir ve
# "tasi" onerilir (Move-Item ... build\claude1_old_*). Engelleme: cikis kodu 2 + stderr (Claude'a iletilir).
$ErrorActionPreference = 'Stop'
try { $payload = [Console]::In.ReadToEnd() | ConvertFrom-Json } catch { exit 0 }
$cmd = [string]$payload.tool_input.command
if ([string]::IsNullOrWhiteSpace($cmd)) { exit 0 }

$deleteVerb = '(?i)(\bRemove-Item\b|(^|[\s;|&(])(rm|del|rd|rmdir|ri)\s|\bClear-Content\b|\[IO\.(File|Directory)\]::Delete|\bRemove-ItemProperty\b)'
if ($cmd -notmatch $deleteVerb) { exit 0 }

# Silme hedefi bu alanlardan birinde ise serbest.
$allowed = @(
    '(?i)\$env:TEMP', '(?i)AppData\\Local\\Temp', '(?i)\\scratchpad', '(?i)\$sp\b', '(?i)\$tmp\b',
    '(?i)build\\\d{2}_\d{2}_\d{4}_\d{2}_\d{2}_\d{2}', '(?i)uxb_model_runs_'
)
foreach ($a in $allowed) { if ($cmd -match $a) { exit 0 } }

[Console]::Error.WriteLine("ENGEL (guard_delete): bu projede git yok, kalici silme geri alinamaz. Silmek yerine TASI: " +
    "Move-Item <hedef> build\claude1_old_<ad> (ya da %TEMP% altina). Gecici alanlar (TEMP, scratchpad, build\<tarih-saat>) serbesttir. " +
    "Silme gercekten gerekliyse once hedefi inceleyip Mete'den acik onay al.")
exit 2
