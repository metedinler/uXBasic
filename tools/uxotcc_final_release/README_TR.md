# UXOTCC — Küçük Bellekli Çift Hedef Self-Host Derleyici

UXOTCC, Fabrice Bellard’ın OTCC yaklaşımındaki küçük çekirdek, doğrudan
ayrıştırma ve az ara durum fikrini; uXBasic ile yazılmış bir Stage-0 bootstrap
hostu üzerinden Win64 ve WebAssembly hedeflerine taşır.

## Proje sınırı

Bu paket uXBasic tarafındaki son aşamadır.

```text
src/uxotcc.uxb
```

bundan sonra yalnız bootstrap Stage-0 olarak korunacaktır. Yeni dil özellikleri
ve optimizasyonlar:

```text
bootstrap/final/uxotcc.c
```

üzerinde geliştirilecektir. Yani bu noktadan sonra proje **UXOTCC projesidir**.

## Mimari

```text
uXBasic Stage-0
    -> UX-C2 tek dosyalı kaynak
    -> Stage-1 UXOTCC
    -> Stage-2 UXOTCC
    -> Stage-3 deterministik doğrulama

Tiny C / UX-C2 kaynak
    -> akış lexerı
    -> recursive-descent parser
    -> yalnız geçerli fonksiyonun düz MIR tamponu
       -> Win64 NASM
       -> host x64 assembly
       -> WAT
    -> MIR tamponunu temizle
```

Bütün program AST’si tutulmaz. Lexer, isim havuzu, MIR ve üç emitter tek dosyalı
`bootstrap/final/uxotcc.c` içindedir.

## Platform köprüsü

```text
bootstrap/platform/uxotcc_platform.c
```

yalnız aşağıdaki işleri yapar:

- kaynak dosyasını okuma,
- üç çıktı dosyasını açma,
- karakter, tamsayı ve sabit metin parçası yazma,
- hata konumu bildirme,
- dosyaları kapatma.

Platform köprüsünde lexer, parser, sembol çözümleme, MIR veya backend karar
mantığı bulunmaz.

## UX-C2 self-host yüzeyi

- `int` fonksiyonları ve prototipleri
- 0–4 parametre ve 0–4 çağrı argümanı
- yerel `int`
- global `int`
- sabit boyutlu global `int[]`
- global/yerel atama
- `a[i]` okuma ve yazma
- `return`, `if/else`, `while`, `break`
- rekürsiyon
- `+ - * / %`
- `== != < <= > >=`
- unary `-` ve `!`
- satır ve blok yorumları

Tam C standardı hedeflenmez. Pointer, `char`, `struct`, preprocessor, `for`,
`switch`, variadic çağrı ve libc kaynak dili bilinçli olarak kapsam dışıdır.

## Self-host doğrulaması

GCC seed ile gerçek zincir çalıştırıldı:

```text
seed -> Stage-1 -> Stage-2 -> Stage-3
```

Stage-2 ve Stage-3 çıktıları birebir aynıdır:

```text
Win64 ASM  3d1c2026acbd0fe68624ceb1d47d08814ad0f130f590f79748581c9b0df49fbf
Host x64   168f30633c5ca684cb39e7bffd48cf852f445d2cf6e5cb91ee8bf331a651fe1f
WAT        8acacbf1b636a5fd743a7f3f525d458cd6354e305951acc229346489ea6f093c
```

Pozitif test sonuçları:

```text
arithmetic      42
break            7
fib             55
globals_arrays  42
locals          42
return42        42
sum4            42
while_sum       55
```

## Windows’ta nihai uXBasic kapısı

Bu çalışma ortamında güncel `uxb.exe` bulunmadığından yalnız aşağıdaki kapı
kullanıcının Windows sisteminde çalıştırılmalıdır:

```powershell
.\bootstrap\scripts\bootstrap_windows.ps1 `
  -Uxb "C:\...\uxb\bin\uxb.exe" `
  -Gcc "C:\msys64\ucrt64\bin\gcc.exe" `
  -Nasm "C:\Program Files\NASM\nasm.exe"
```

Beklenen:

```text
UXOTCC_FINAL_SELF_HOST_PASS
Final compiler: build\uxotcc.exe
```

Tüm komutlar için `COMMANDS_TR.md`, teknik kapanış için
`bootstrap/FINAL_STAGE_COMPLETE_TR.md` dosyasına bakın.
