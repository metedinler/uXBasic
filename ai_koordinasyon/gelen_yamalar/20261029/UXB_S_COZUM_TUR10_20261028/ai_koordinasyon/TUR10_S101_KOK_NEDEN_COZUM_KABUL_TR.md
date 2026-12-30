# uXBasic 10. Tur | S-101 ayrılmamış dinamik diziler

**Temel:** `uxb(20261027-214554).zip` ve 1–9. turların **uygulanmış** birleşik yaması. Kaynak üzerinde 10. tur değişiklikleri bu birikimli kopyaya yazıldı. Orijinal arşiv değiştirilmedi.

## 1. Kök neden

1. `src/parser/parser/parser_stmt_decl_dim_redim.fbs::ParseDimDeclarator` açılan `(` işaretinden sonra koşulsuz `ParseDimBound()` çağırıyor. `DIM a() AS I32` bu yüzden `)` konumunda ayrıştırılamıyor.
2. AST/MIR yollarında `DIM_BOUNDS` düğümünün sıfır çocuğu mevcut kodda hata kabul ediliyor. Bu, **tek boyutlu fakat henüz ayrılmamış** bir dizi ile **bozuk/eksik sınır** arasındaki ayrımın bulunmamasından kaynaklanıyor.
3. `MIRLowerArrayBoundsCall` boyut sayısını ilk `DIM_BOUNDS` düğümünün çocuk sayısından çıkarıyor. Boş bildirim 0 boyut sanılırsa `LBOUND/UBOUND` hatalı reddediliyor veya 0 boyutlu dizinin sınırı derleme zamanında çözümlenmeye çalışılıyor.
4. Legacy AST-x64 `X64SdaCompute` sıfır çocuklu DIM'i dinamik dizi olarak kaydetmiyor; MIR-x64'in normal `EnsureArraySlot` yolu `upper < lower` sınırını reddediyor. Oysa sıfır elemanlı descriptor'un başlangıç durumu `[data=0,lower=0,upper=-1]` olabilir.

## 2. Önerilen ve çalışma kopyasına uygulanan çözüm

### Parser

`DIM a()` için mevcut `DIM_BOUNDS` AST düğümü boş çocuklu tutulur, `op="UNALLOCATED_ARRAY"` ile işaretlenir. Yeni AST düğüm türü veya yeni genel sözdizim belirteci eklenmez. `REDIM a()` **geçersiz** kalır. `DIM a() AS T = expr` bir başlatıcı kabul etmez. `DIM ATOMIC` depolama niteliği `DIM_DECL.op` alanında korunur; boş dizi işareti yalnız sınır düğümüne yazılır.

### AST

`ExecEvalDIM` boş sınır işareti için `ARRAY` değerini ve 1 boyutlu bildirim bilgisini yazar, mevcut `ExecArrayResizeVar(es, name, 0, -1, 0)` üzerinden 0 elemanlı kayıt oluşturur. Bellek ayrılmaz; `REDIM` normal yolundan yürür. Boş dizide erişimler mevcut sınır denetimine tabidir.

### MIR + yorumlayıcı

MIR yeni opcode yerine mevcut `DIM` komutunu `(name,0,-1,elemStride,type,"UNALLOCATED")` altı operandla üretir. Runtime heap'in zaten mevcut `count=0/lower=0/upper=-1` başlangıcına dokunulmaz; yalnız `boundsDeclared=1` işaretlenir. `MIRLowerArrayBoundsCall` böyle bildirimi bir boyutlu, **runtime sınırları okunacak** dizi sayar. 6. operand MIR JSON ile taşınmalıdır; bağımsız import/export doğrulaması henüz yapılmadı.

### Native MIR-x64

`MIRX64EmitDimArray` boş-dizi işaretinde var olan 24 baytlık descriptor'u *ayırma yapmadan* kurar: `0,0,-1`. Yordam yerellerinde 24 baytlık çerçeve descriptor'u, globalde BSS descriptor'u kullanılır. `REDIM` mevcut `__uxb_rt_array_resize` yolundan sürer; sıfırdan yeniden boyutlandırmanın gerçek Win64 ABI testi gerekiyor.

### Legacy AST-x64

`X64SdaCompute` sıfır çocuklu, açıkça işaretlenmiş bildirimi dinamik dizi sayar. `X64EmitSdaDeclaration` depolamayı ve descriptor'u oluşturur fakat `DIM` anında yeniden boyutlandırma yapmaz; `0,0,-1` yazar. Sonraki `REDIM`, var olan S-529 yolunu kullanır.

### JS/WASM

Mevcut JS `ux.arrayNew(0, ...)` ve WASM bridge `case 80` sıfır uzunluklu dizileri kabul ediyor. `LBOUND=0`, `UBOUND=-1`, `REDIM`/`PRESERVE` için yeni runtime API gerekmiyor. Bu iki sağlayıcının gerçek runtime kodu bağımsız Node testinde kontrol edildi. **Compiler-to-JS/WAT** uçtan uca testi henüz yapılmadı.

## 3. Kanıt ve doğrulama

| Kontrol | Sonuç |
|---|---|
| 9. tur birikimli yama 27 Ekim kaynağına uygulandı | PASS |
| 10. tur bağımsız patch uygulanması/geri alınması ve dosya eşitliği | PASS |
| 1–10 birikimli patch uygulanması/geri alınması ve dosya eşitliği | PASS (önceki turların satır sonu kaynaklı whitespace uyarıları var) |
| Gerçek JS runtime dizi testleri | 8/8 PASS |
| WASM kaynak bridge içindeki 80–85 çağrılarının Node üzerinde doğrudan testi | 6/6 PASS |
| Gerçek FreeBASIC derlemesi | NOT RUN (fbc bulunmuyor) |
| AST/MIR/native/legacy/JS/WASM uXBasic program kabulü | NOT RUN (çalıştırılabilir uxb ve Windows arka uçları yok) |

**Açık sınırlamalar:** `CLASS[]`/`TYPE[]` ve kapsamlara ilişkin tam parity, MIR round-trip, Win64 host runtime `REDIM`, yerel tekrar giriş/özyineleme, WASM gerçek modül çalıştırma. S-103 ayrı ele alınmaya devam edilmeli. Bu paket **taslak kaynak onarımıdır**, sorun kapanışı değildir.

## 4. Kanonik pozitif testler

- `DIM a() AS I32` → `LBOUND(a)=0`, `UBOUND(a)=-1`.
- `REDIM a(0 TO 5) AS I32` → sınırlar `0,5`; yazma ve okuma mümkün.
- `REDIM PRESERVE a(2 TO 6) AS I32` → örtüşen eleman değeri kalır.
- Yordam yerelinde ve önceki normal `DIM a(2 TO 4)` kullanımında davranış korunur.

**Kanonik negatifler:** Ayrılmamış dizinin elemanına erişim reddedilmeli; `REDIM a()` ve `DIM a() AS I32 = expr` reddedilmeli.

## 5. Koordinasyon ve ana plan

- **S-101:** `KISMEN-YAPILDI`, 10. tur kaynak düzeltmesi uygulanmış çalışma kopyasında, motor kabulü bekliyor. Resmî `SORUN_TAKIP.md` durumunu otomatik kapatma.
- **S-097:** Win64 parametre ABI ve diziler arası aktarma testi bekliyor.
- **S-103:** TYPE[] alan erişimi, JS/runtime, MIR round-trip ve legacy kabulü bekliyor.
- **S-105:** interface dispatch için EXE/JS/WASM testleri bekliyor.
- **S-111:** 9. tur indeks iyileştirmesinden sonra gerçek performans ölçümü gerekiyor.
- **DECLARE:** Kullanılması tercih edilir, yokluğu tek başına ret nedeni değil.
- **SHADOW:** Bu tur değiştirilmedi.

11. turda **önce gerçek FreeBASIC derleme ve uçtan uca DIM a() kabul matrisinin çalıştırılması**, sonra S-103 TYPE[] kalanlarına geçilmesi önerilir. Testi başarısız olan bir durum yamadan bağımsız kapatılmamalı.
