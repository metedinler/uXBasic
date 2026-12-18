$ErrorActionPreference = 'Continue'
$compiler = Resolve-Path '.\bin\uxb_r2_generic.exe'
$positive = Resolve-Path '.\tests\r2_len_selectors\len_selectors.uxb'
$negative = Resolve-Path '.\tests\r2_len_selectors\neg_len_selector.uxb'
& $compiler sem $positive
$posSem = $LASTEXITCODE
& $compiler sem $negative
$negSem = $LASTEXITCODE
Write-Output "POS_SEM_EXIT=$posSem"
Write-Output "NEG_SEM_EXIT=$negSem"
