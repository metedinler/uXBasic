# uX-OTCC — Küçük Bellekli Çift Hedef Akış Derleyicisi

Bu proje, Fabrice Bellard’ın OTCC yaklaşımındaki **küçük çekirdek, doğrudan ayrıştırma ve az ara durum** fikrini uXBasic’in `PIPE`, `EVENT`, `SLOT`, `TRIGGER`, `PARALEL`, `SHELL` ve dosya çıktı yüzeyiyle birleştirir.

Derleyici Windows 11 x64 üzerinde çalışan bir **host programdır**. uXBasic görev sistemi WAT modülüne taşınmaz. Tiny C programının anlamı, fonksiyon başına küçük ve doğrusal MIR üzerinden iki hedefe indirilir:

```text
Tiny C kaynak
    -> akış lexerı
    -> recursive-descent parser
    -> yalnız geçerli fonksiyonun düz MIR tamponu
       -> Win64 NASM
       -> WAT
    -> MIR tamponunu temizle ve sonraki fonksiyona geç
```

## Kaynak-gerçekliği durumu

- Python referans çekirdeği altı programla çalıştırılmıştır: `42, 42, 42, 55, 55, 7`.
- Üretilen örnek Win64 NASM ve WAT dosyaları pakettedir.
- Ana ürün `src/uxotcc.uxb` dosyasıdır.
- Bu çalışma ortamında güncel `bin/uxb.exe`, NASM ve WABT bulunmadığı için uXBasic kaynağının gerçek parser/semantic/x64 koşusu burada yapılamamıştır. Son doğrulama `scripts/build.ps1` ile kullanıcının güncel uXBasic ağacında yapılmalıdır.
- Betik önce küçük görev sözleşmesi probunu, sonra parser, semantic ve MIR verify kapılarını çalıştırır. Bir kapı başarısızsa “çalıştı” kabul etmez.

## Desteklenen Tiny C alt kümesi

```c
int function() { ... }
int function(int one_parameter) { ... }
```

Desteklenenler:

- Ondalık `int` sabitleri
- En fazla bir fonksiyon parametresi
- Yerel `int` tanımı ve atama
- `return`
- `if` / `else`
- `while`
- `break`
- Sıfır veya bir argümanlı fonksiyon çağrısı
- Rekürsiyon
- `+ - * / %`
- `== != < <= > >=`
- Unary `-` ve `!`
- `//` ve `/* ... */` yorumları

Bilinçli olarak desteklenmeyenler açık hata üretmelidir:

- Pointer, dizi, struct, typedef, switch, for
- String ve karakter sabitleri
- Birden fazla parametre/argüman
- Global değişkenler
- C preprocessor
- Floating point

## Bellek modeli

Derleyici bütün program için AST kurmaz. Sabit sınırlar:

- Fonksiyon başına en fazla `4096` MIR kaydı
- Fonksiyon başına en fazla `64` yerel/parametre
- En fazla `64` iç içe döngü

Bir fonksiyon tamamlandığında iki hedefe yazılır ve tampon yeniden kullanılır. Bu nedenle MIR belleği programın toplam büyüklüğüne değil en büyük fonksiyona bağlıdır.

## Neden backendler parser içinde değil?

Parser x64 byte yazmaz ve WAT satırı üretmez. Önce ortak, stack tabanlı MIR oluşturur. Örneğin:

```c
return fib(n - 1) + fib(n - 2);
```

mantıksal olarak şu kayıtlara dönüşür:

```text
LOAD n
CONST 1
SUB
CALL fib, 1
LOAD n
CONST 2
SUB
CALL fib, 1
ADD
RET
```

Bu kayıtlar Win64 NASM’de register/stack komutlarına, WAT’ta `local.get`, `i32.sub`, `call`, `i32.add` ve `return` komutlarına çevrilir.

## Hızlı doğrulama

Önce algoritmik referans testleri:

```powershell
Set-Location .\uxotcc_dual_target
python .\tests\static_contract_check.py
python .\tests\test_reference.py
python .\reference\uxotcc_reference.py .\examples\fib.c `
  --asm .\build\reference_fib.asm `
  --wat .\build\reference_fib.wat `
  --run-mir
```

Beklenen son değer:

```text
55
```

## Güncel uXBasic ile gerçek üretim

```powershell
Set-Location .\uxotcc_dual_target
.\scripts\build.ps1 `
  -Uxb "C:\Users\mete\Downloads\BasicOyunSource\UXBc_Clean\UXBc\uxb\bin\uxb.exe" `
  -Source "examples\fib.c"
```

Betik sırasıyla:

1. `contract_probe.uxb` parser kapısını çalıştırır.
2. Tam derleyiciyi `par` ile sınar.
3. Semantic JSON üretir.
4. MIR üretip doğrular.
5. uX-OTCC host EXE’sini üretir ve çalıştırır.
6. `build/program.asm` ve `build/program.wat` varlığını denetler.
7. NASM ile Win64 object üretir.
8. GCC/MinGW ile EXE bağlar.
9. WABT ile WASM üretir.
10. Wasmtime varsa `main` exportunu çalıştırır.

Yalnız kaynak üretimini denemek için:

```powershell
.\scripts\build.ps1 -Uxb "...\bin\uxb.exe" -Source "examples\return42.c" -SkipNative -SkipWasm
```

## Üretilen Win64 kodun çağrı sözleşmesi

- İlk ve tek `int` parametre `ECX` üzerinden alınır.
- Sonuç `EAX` ile döner.
- Her çağrı öncesi 32 bayt shadow space ayrılır.
- Geçici ifade değerleri native stack üzerinde tutulur.
- Stack hizası, o andaki ifade-stack derinliğine göre 32 veya 40 baytlık çağrı alanıyla korunur.
- Nonvolatile register kullanılmaz.

## Olay ve paralellik modeli

Çekirdek derlemenin doğruluğu `PARALEL` görevlerin bitmesine bağlı değildir. `PIPE` gerçek derleme hattını, `EVENT` ilerleme ve hedef bildirimlerini taşır. İsteğe bağlı NASM/WAT doğrulayıcıları `PARALEL` görevlerdir; `ENABLE_ASYNC_VALIDATE=1` olduğunda tetiklenir.

Bu seçim önemlidir: görev runtime’ında sorun olsa bile Tiny C -> NASM/WAT üretim çekirdeği deterministik kalır.

## Proje dosyaları

```text
src/uxotcc.uxb              Ana uXBasic derleyici
src/uxotcc_config.uxbh      Kaynak ve çıktı ayarları
src/contract_probe.uxb      PIPE/EVENT/PARALEL/SLOT/TRIGGER probu
reference/                  Aynı gramer ve MIR’in test edilebilir Python aynası
examples/                   Tiny C pozitif testleri
scripts/build.ps1           Gerçek uXBasic + NASM + WABT kapısı
tests/                      Referans ve statik sözleşme testleri
docs/                       Mimari ve doğrulama notları
```

## Bu ortamda alınan ek x64 kanıtı

Python referansın ürettiği `build/reference_fib.asm`, yalnız sözdizimi dönüştürülerek Clang’ın Intel-syntax assemblerına verildi ve `x86-64 COFF` object üretildi. Object, `lld-link` ile PE32+ DLL’e bağlandı; `fib` ve `main` exportları görüldü. Bu test:

- x64 instruction seçimlerini,
- Win64 `ECX/EAX` parametre-dönüş düzenini,
- recursive `call` relocationlarını,
- 32/40 bayt shadow/alignment düzenini

assembler/linker seviyesinde doğrular. Güncel uXBasic emitterının aynı metni ürettiği ise `scripts/build.ps1` sonrasında `tools_compare_outputs.py` ile karşılaştırılır.
