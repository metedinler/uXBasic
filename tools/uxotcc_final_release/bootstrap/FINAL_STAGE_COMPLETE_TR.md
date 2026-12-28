# UXOTCC Son uXBasic Aşaması — UX-C2 Kapısı

## Dondurulan sınır

Bu paketle uXBasic tarafındaki son geliştirme sınırı tanımlandı. Bundan sonraki
çalışma uXBasic dilini genişletme işi değil, UXOTCC derleyicisinin kendi gelişimidir.

Stage-0 kaynak dosyası:

```text
src/uxotcc.uxb
```

Tek dosyalı self-host kaynak:

```text
bootstrap/final/uxotcc.c
```

Platform köprüsü:

```text
bootstrap/platform/uxotcc_platform.c
```

Platform köprüsünde lexer, parser, isim havuzu, MIR veya backend karar mantığı
yoktur. Yalnız kaynak dosyasını okur, üç çıktı dosyasını açar, karakter/sayı/sabit
metin parçası yazar ve hata konumunu bildirir.

## UX-C2 yüzeyi

Stage-0 aşağıdaki küçük self-host C yüzeyine göre güncellendi:

- `int` fonksiyon tanımı ve prototipi
- sıfır ila dört parametre
- sıfır ila dört çağrı argümanı
- yerel `int`
- global `int`
- sabit boyutlu global `int[]`
- global ve yerel atama
- `a[i]` okuma ve `a[i] = x` yazma
- `return`, `if/else`, `while`, `break`
- rekürsif ve normal fonksiyon çağrıları
- `+ - * / %`
- `== != < <= > >=`
- unary `-` ve `!`
- satır ve blok yorumları

Bilinçli olarak eklenmeyenler:

- pointer ve `char`
- `struct`, `union`, `enum`
- preprocessor
- `for`, `switch`, `goto`
- variadic çağrı
- tam C standardı

## Yeni MIR işlemleri

```text
OP_GLOBAL_LOAD  = 27
OP_GLOBAL_STORE = 28
OP_ARRAY_LOAD   = 29
OP_ARRAY_STORE  = 30
```

Bu işlemler hem Win64 NASM hem WAT backendine eklendi.

## Gerçek self-host doğrulaması

Bu çalışma ortamında GCC seed kullanılarak aşağıdaki zincir gerçekten çalıştırıldı:

```text
bootstrap/final/uxotcc.c + uxotcc_platform.c
    -> seed UXOTCC
    -> Stage-1 host assembly
    -> Stage-1 executable
    -> Stage-2 host/Win64/WAT
    -> Stage-2 executable
    -> Stage-3 host/Win64/WAT
```

Stage-2 ve Stage-3 çıktıları:

```text
WIN64 ASM : IDENTICAL
HOST X64  : IDENTICAL
WAT       : IDENTICAL
```

SHA-256:

```text
Win64:    3d1c2026acbd0fe68624ceb1d47d08814ad0f130f590f79748581c9b0df49fbf
Host x64: 168f30633c5ca684cb39e7bffd48cf852f445d2cf6e5cb91ee8bf331a651fe1f
WAT:      8acacbf1b636a5fd743a7f3f525d458cd6354e305951acc229346489ea6f093c
```

Çalıştırılan programlar:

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

## Henüz bu ortamda çalıştırılamayan tek kapı

Bu Linux çalışma ortamında güncel `uxb.exe` bulunmadığı için aşağıdaki gerçek
uXBasic kapıları burada çalıştırılamadı:

```text
uxb par
uxb sem
uxb mir
uxb bld
```

`src/uxotcc.uxb` kaynak düzeyinde UX-C2 için güncellendi ve yapısal denetimde
SUB/FUNCTION/PIPE/EVENT/PARALEL blok sayıları dengeli bulundu. Nihai uXBasic
kanıtı kullanıcının Windows ortamındaki güncel `uxb.exe` ile alınmalıdır.
