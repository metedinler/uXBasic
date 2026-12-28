<#
.SYNOPSIS
  uXBasic dış araç konum bulucu. config\uxb_araclar.json dosyasını üretir/yeniler.

.DESCRIPTION
  uxb.exe ve derleme betikleri dış araçların (NASM, 64 bit MinGW gcc/g++, wat2wasm, Node,
  Python, Lua, SWI-Prolog, FreeBASIC fbc64) yerini bu dosyadan okur; kaynakta makineye özgü
  sabit yol yazılmaz (YAPAY_ZEKA_KURALLARI.md §8). Betik her aracı sırayla şuralarda arar:
    1. ortam değişkeninde verilmiş yol (UXB_ASM_PATH, UXB_WAT2WASM ...),
    2. uxb klasörünün kendi tools\ alt klasörü,
    3. bilinen kurulum klasörleri (Program Files, %LOCALAPPDATA%\Programs, C:\msys64 ...),
    4. PATH.
  gcc/g++ yalnız 64 bit ise kabul edilir (`gcc -dumpmachine` x86_64 içermeli): PATH'teki ilk
  gcc 32 bitlik bir FPC gcc'si olabilir.
  -Derin verilirse bulunamayan araçlar sabit disklerde (en çok 5 klasör derinliğinde) aranır.

  İki gcc (Mete kararı 2026-12-16):
    gcc / gpp                 VARSAYILAN. `uxb bld` native programları bununla bağlar; bu makinede
                              CodeBlocks MinGW 14.2.0 (bütün native testler bununla geçti).
    gcc_alternatif / gpp_...  SEÇENEK. Bulunan ikinci 64 bit kurulum (bu makinede MSYS2 ucrt64).
                              runtime_ext\*\build_*.bat DLL betikleri GMP/MPFR/OpenBLAS kitaplıkları
                              için bunu kendileri kullanır. Varsayılanı değiştirmek için UXB_CC_PATH /
                              UXB_CXX_PATH ortam değişkeni ya da bu dosyada `gcc` yolu.

.PARAMETER PathEkle
  Kullanıcı ortam değişkenlerine yazar (HKCU\Environment): UXB_HOME, UXB_TOOLS_JSON ve PATH'in
  SONUNA yalnız uxb\bin (zaten varsa eklenmez). Araç klasörleri bilerek eklenmez: iki ayrı gcc
  PATH'e girerse hangisinin seçileceği sıraya kalır; araçlar bu json dosyasından bulunur.
  Yeni açılan terminallerde `uxb` her klasörden çalışır.

.PARAMETER DllTopla
  Derleyicinin ÇALIŞMA dosyalarını (uxb_runtime.dll + libuxb_runtime.dll.a ve bağımlılıkları, F80/F128/büyük sayı
  kitaplıkları, bin\compiler_interpreter_runtime.json içindeki yorumlayıcı DLL'leri) arar. Sıra: bin, build\runtime\*,
  native\uxb_runtime\build, dist\runtime_ext, dist\libraries\bin|lib, C:\msys64\ucrt64\bin; -Derin ile sabit diskler.
  bin'de OLMAYAN dosyayı bulunan en yeni kopyadan bin'e kopyalar (bin'dekinin üzerine yazmaz). Sonuç
  bin\uxb_calisma_dosyalari.json'a yazılır (dosya, durum, kaynak, sha256). Eksik kalan varsa çıkış kodu 1.
  Derleyici çalışma zamanını önce kendi klasöründe (bin) aradığı için bundan sonra ortam değişkeni gerekmez.

.PARAMETER Denetle
  Dosyayı yeniden yazmaz; mevcut dosyadaki her yolun hâlâ var olduğunu denetler.
  Zorunlu araç (nasm, gcc) eksikse çıkış kodu 1.

.EXAMPLE
  pwsh -NoProfile -File tools\uxb_arac_bul.ps1
  pwsh -NoProfile -File tools\uxb_arac_bul.ps1 -PathEkle
  pwsh -NoProfile -File tools\uxb_arac_bul.ps1 -Denetle
  pwsh -NoProfile -File tools\uxb_arac_bul.ps1 -DllTopla
  pwsh -NoProfile -File tools\uxb_arac_bul.ps1 -Derin -Cikti D:\baska\uxb_araclar.json
#>
param(
    [switch]$PathEkle,
    [switch]$Denetle,
    [switch]$Derin,
    [switch]$DllTopla,
    [string]$Cikti = ''
)
$ErrorActionPreference = 'Stop'
$UxbHome = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
if (-not $Cikti) { $Cikti = Join-Path $UxbHome 'config\uxb_araclar.json' }

$progFiles = @($env:ProgramFiles, ${env:ProgramFiles(x86)}, (Join-Path $env:LOCALAPPDATA 'Programs')) | Where-Object { $_ }

# anahtar -> (exe adı, ortam değişkeni, aday klasörler, zorunlu mu)
$tanim = [ordered]@{
    uxb      = @{ exe = 'uxb.exe';      env = '';             yer = @("$UxbHome\bin");                                                   zorunlu = $true }
    nasm     = @{ exe = 'nasm.exe';     env = 'UXB_ASM_PATH'; yer = @("$UxbHome\tools\nasm") + ($progFiles | % { "$_\NASM"; "$_\CodeBlocks\MinGW\bin" }); zorunlu = $true }
    # Sıra önemli: uxb'nin kendi araç klasörü, sonra native derlemenin 2026-12'ye kadar kullandığı
    # CodeBlocks MinGW (eski sabit yol), sonra öteki 64 bit MinGW kurulumları.
    gcc      = @{ exe = 'gcc.exe';      env = 'UXB_CC_PATH';  yer = @("$UxbHome\tools\mingw64\bin") + ($progFiles | % { "$_\CodeBlocks\MinGW\bin" }) + @('C:\msys64\ucrt64\bin', 'C:\msys64\mingw64\bin', 'C:\mingw64\bin', 'C:\TDM-GCC-64\bin') + ($progFiles | % { "$_\mingw-w64\x86_64\mingw64\bin" }); zorunlu = $true; bit64 = $true; alternatif = $true }
    gpp      = @{ exe = 'g++.exe';      env = 'UXB_CXX_PATH'; yer = @("$UxbHome\tools\mingw64\bin") + ($progFiles | % { "$_\CodeBlocks\MinGW\bin" }) + @('C:\msys64\ucrt64\bin', 'C:\msys64\mingw64\bin', 'C:\mingw64\bin', 'C:\TDM-GCC-64\bin') + ($progFiles | % { "$_\mingw-w64\x86_64\mingw64\bin" }); zorunlu = $false; bit64 = $true; alternatif = $true }
    wat2wasm = @{ exe = 'wat2wasm.exe'; env = 'UXB_WAT2WASM'; yer = @("$UxbHome\tools\wabt\bin");                                         zorunlu = $false }
    fbc64    = @{ exe = 'fbc64.exe';    env = '';             yer = @(Get-ChildItem "$UxbHome\tools" -Directory -Filter 'FreeBASIC*win64*' -ErrorAction SilentlyContinue | % FullName) + ($progFiles | % { "$_\FreeBASIC" }); zorunlu = $false }
    node     = @{ exe = 'node.exe';     env = '';             yer = ($progFiles | % { "$_\nodejs" });                                    zorunlu = $false }
    python   = @{ exe = 'python.exe';   env = '';             yer = @(Get-ChildItem (Join-Path $env:LOCALAPPDATA 'Programs\Python') -Directory -ErrorAction SilentlyContinue | Sort-Object Name -Descending | % FullName); zorunlu = $false }
    lua      = @{ exe = 'lua.exe';      env = '';             yer = @("$UxbHome\tools\lua") + ($progFiles | % { "$_\Lua\bin"; "$_\Lua" }); zorunlu = $false }
    swipl    = @{ exe = 'swipl.exe';    env = '';             yer = @("$UxbHome\tools\swipl\bin") + ($progFiles | % { "$_\swipl\bin" }); zorunlu = $false }
}

function Test-Bit64([string]$gccExe) {
    try { $m = & $gccExe -dumpmachine 2>$null; return ($m -match 'x86_64') } catch { return $false }
}
function Get-Surum([string]$key, [string]$exe) {
    $arg = switch ($key) { 'nasm' { '-v' } 'uxb' { '--version' } 'lua' { '-v' } 'fbc64' { '-version' } default { '--version' } }
    try {
        $j = Start-Job { param($e, $a) & $e $a 2>&1 | Select-Object -First 1 } -ArgumentList $exe, $arg
        if (Wait-Job $j -Timeout 10) { $o = Receive-Job $j } else { $o = '' }
        Remove-Job $j -Force
        return ([string]$o).Trim()
    } catch { return '' }
}
# Varsayılandan farklı klasördeki ilk 64 bit aday (yalnız bilinen klasörler ve PATH; ortam değişkeni değil).
function Find-Alternatif($t, [string]$varsayilan) {
    $adaylar = @($t.yer | Where-Object { $_ } | ForEach-Object { Join-Path $_ $t.exe }) + @(Get-Command $t.exe -All -ErrorAction SilentlyContinue | % Source)
    $vk = if ($varsayilan) { (Split-Path $varsayilan).TrimEnd('\') } else { '' }
    foreach ($a in $adaylar) {
        if (-not (Test-Path -LiteralPath $a -PathType Leaf)) { continue }
        $p = (Resolve-Path -LiteralPath $a).Path
        if ((Split-Path $p).TrimEnd('\') -ieq $vk) { continue }
        if (-not (Test-Bit64 $p)) { continue }
        return $p
    }
    return ''
}
function Find-Arac([string]$key, $t) {
    $adaylar = New-Object System.Collections.Generic.List[string]
    if ($t.env) { $v = [Environment]::GetEnvironmentVariable($t.env); if ($v) { if ($v -like '*.exe') { $adaylar.Add($v) } else { $adaylar.Add((Join-Path $v $t.exe)) } } }
    foreach ($d in $t.yer) { if ($d) { $adaylar.Add((Join-Path $d $t.exe)) } }
    foreach ($c in @(Get-Command $t.exe -All -ErrorAction SilentlyContinue)) { $adaylar.Add($c.Source) }
    foreach ($a in $adaylar) {
        if (-not (Test-Path -LiteralPath $a -PathType Leaf)) { continue }
        if ($t.bit64 -and -not (Test-Bit64 $a)) { continue }
        return (Resolve-Path -LiteralPath $a).Path
    }
    if ($Derin) {
        foreach ($drv in (Get-PSDrive -PSProvider FileSystem | ? { $_.Root -match '^[A-Z]:\\$' } | % Root)) {
            $hit = Get-ChildItem $drv -Filter $t.exe -Recurse -Depth 5 -File -ErrorAction SilentlyContinue |
                   Where-Object { -not $t.bit64 -or (Test-Bit64 $_.FullName) } | Select-Object -First 1
            if ($hit) { return $hit.FullName }
        }
    }
    return ''
}

if ($DllTopla) {
    $bin = Join-Path $UxbHome 'bin'
    $gerekli = [System.Collections.Generic.List[string]]::new()
    foreach ($n in @('uxb_runtime.dll', 'libuxb_runtime.dll.a', 'libuv-1.dll', 'libtbb12.dll', 'libwinpthread-1.dll',
                     'libgcc_s_seh-1.dll', 'libstdc++-6.dll', 'uxb_fp80.dll', 'uxb_fp128.dll', 'uxb_bigfp.dll',
                     'libgmp-10.dll', 'libmpfr-6.dll', 'libquadmath-0.dll', 'uxlogic.dll')) { $gerekli.Add($n) }
    $manifest = Join-Path $bin 'compiler_interpreter_runtime.json'
    if (Test-Path $manifest) {
        foreach ($f in (Get-Content $manifest -Raw | ConvertFrom-Json).files) { if (-not $gerekli.Contains($f.name)) { $gerekli.Add($f.name) } }
    }
    $yerler = @($bin) + @(Get-ChildItem (Join-Path $UxbHome 'build\runtime') -Directory -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | ForEach-Object FullName) +
              @((Join-Path $UxbHome 'native\uxb_runtime\build'), (Join-Path $UxbHome 'dist\runtime_ext'), (Join-Path $UxbHome 'dist\libraries\bin'),
                (Join-Path $UxbHome 'dist\libraries\lib'), 'C:\msys64\ucrt64\bin')
    $kayit = @(); $eksik = 0
    foreach ($ad in $gerekli) {
        $hedef = Join-Path $bin $ad
        if (Test-Path -LiteralPath $hedef) {
            $kayit += [ordered]@{ dosya = $ad; durum = 'bin'; kaynak = $hedef; sha256 = (Get-FileHash -LiteralPath $hedef).Hash }
            continue
        }
        $adaylar = @($yerler | ForEach-Object { Join-Path $_ $ad } | Where-Object { Test-Path -LiteralPath $_ } | Get-Item)
        if (-not $adaylar -and $Derin) {
            foreach ($drv in (Get-PSDrive -PSProvider FileSystem | Where-Object { $_.Root -match '^[A-Z]:\\$' } | ForEach-Object Root)) {
                $adaylar += @(Get-ChildItem $drv -Filter $ad -Recurse -Depth 6 -File -ErrorAction SilentlyContinue | Select-Object -First 3)
            }
        }
        $en = $adaylar | Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if ($en) {
            Copy-Item -LiteralPath $en.FullName -Destination $hedef
            $kayit += [ordered]@{ dosya = $ad; durum = 'kopyalandi'; kaynak = $en.FullName; sha256 = (Get-FileHash -LiteralPath $hedef).Hash }
            Write-Output ("kopyalandi {0,-34} <- {1}" -f $ad, $en.FullName)
        } else {
            $eksik++
            $kayit += [ordered]@{ dosya = $ad; durum = 'BULUNAMADI'; kaynak = ''; sha256 = '' }
            Write-Output ("BULUNAMADI {0}" -f $ad)
        }
    }
    $sonucDosya = Join-Path $bin 'uxb_calisma_dosyalari.json'
    [ordered]@{ schema = 'uxb.runtime_files.v1'; olusturma = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss'); uxb_home = $UxbHome
                aciklama = 'tools\uxb_arac_bul.ps1 -DllTopla ile uretilir. bin = derleyicinin calisma dosyalarinin tek yeri.'
                dosyalar = $kayit } | ConvertTo-Json -Depth 4 | Set-Content $sonucDosya -Encoding utf8
    Write-Output ("calisma dosyalari: {0} gerekli, {1} eksik -> {2}" -f $gerekli.Count, $eksik, $sonucDosya)
    Get-Job -ErrorAction SilentlyContinue | Remove-Job -Force -ErrorAction SilentlyContinue
    exit ([int]($eksik -gt 0))
}

if ($Denetle) {
    if (-not (Test-Path $Cikti)) { Write-Output "YOK: $Cikti (once tools\uxb_arac_bul.ps1 calistirin)"; exit 1 }
    $j = Get-Content $Cikti -Raw | ConvertFrom-Json
    $eksik = 0
    foreach ($k in $tanim.Keys) {
        $p = $j.$k
        $durum = if ($p -and (Test-Path -LiteralPath $p)) { 'TAMAM' } elseif ($tanim[$k].zorunlu) { $eksik++; 'EKSIK(zorunlu)' } else { 'eksik' }
        Write-Output ("{0,-9} {1,-15} {2}" -f $k, $durum, $p)
    }
    exit ([int]($eksik -gt 0))
}

$sonuc = [ordered]@{
    schema     = 'uxb.tools.v1'
    olusturma  = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
    uxb_home   = $UxbHome
    aciklama   = 'tools\uxb_arac_bul.ps1 ile uretilir; elle duzeltilebilir. Anahtar = arac, deger = exe tam yolu.'
}
$surumler = [ordered]@{}
foreach ($k in $tanim.Keys) {
    $p = Find-Arac $k $tanim[$k]
    $sonuc[$k] = $p
    $surumler[$k + '_surum'] = if ($p) { Get-Surum $k $p } else { '' }
    $durum = if ($p) { 'bulundu' } elseif ($tanim[$k].zorunlu) { 'BULUNAMADI (zorunlu)' } else { 'bulunamadi' }
    Write-Output ("{0,-9} {1,-22} {2}" -f $k, $durum, $p)
}
foreach ($k in @($tanim.Keys | Where-Object { $tanim[$_].alternatif })) {
    $alt = Find-Alternatif $tanim[$k] $sonuc[$k]
    $sonuc[$k + '_alternatif'] = $alt
    $surumler[$k + '_alternatif_surum'] = if ($alt) { Get-Surum $k $alt } else { '' }
    if ($alt) { Write-Output ("{0,-9} {1,-22} {2}" -f ($k + '*'), 'secenek', $alt) }
}
$sonuc['gcc_not'] = 'gcc/gpp VARSAYILAN: uxb bld native baglama bununla yapilir. gcc_alternatif/gpp_alternatif SECENEK: runtime_ext DLL betikleri (GMP/MPFR/OpenBLAS) MSYS2 ucrt64 kullanir. Varsayilani degistirmek: UXB_CC_PATH/UXB_CXX_PATH ya da bu dosyada gcc yolu.'
foreach ($k in $surumler.Keys) { $sonuc[$k] = $surumler[$k] }
New-Item -ItemType Directory -Force (Split-Path $Cikti) | Out-Null
$sonuc | ConvertTo-Json | Set-Content $Cikti -Encoding utf8
Write-Output "yazildi: $Cikti"

if ($PathEkle) {
    [Environment]::SetEnvironmentVariable('UXB_HOME', $UxbHome, 'User')
    [Environment]::SetEnvironmentVariable('UXB_TOOLS_JSON', $Cikti, 'User')
    $userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
    $parts = @($userPath -split ';' | Where-Object { $_ })
    $ekle = @("$UxbHome\bin")
    $eklenen = @()
    foreach ($d in ($ekle | Select-Object -Unique)) {
        if ($parts | Where-Object { $_.TrimEnd('\') -ieq $d.TrimEnd('\') }) { continue }
        $parts += $d; $eklenen += $d
    }
    [Environment]::SetEnvironmentVariable('Path', ($parts -join ';'), 'User')
    Write-Output "UXB_HOME=$UxbHome"
    Write-Output "UXB_TOOLS_JSON=$Cikti"
    Write-Output ("PATH'e eklenen: " + ($(if ($eklenen) { $eklenen -join '; ' } else { '(hepsi zaten vardi)' })))
    Write-Output 'Yeni acilan terminallerde gecerli olur.'
}
