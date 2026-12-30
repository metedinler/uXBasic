# S-057–S-118 — 15. turda sayısal sıraya eklenen somut yeni çözüm kuyrukları

Yalnız açık/kısmi kayıtlar; kapanmış S-057–S-071 ve birçok ara numara tekrar listelenmiyor. `05_S057_S118_SIRALI_ACIK_ENVANTER.csv` kaynak başlıklarını ve satırlarını içerir.

| Kimlik | Teknik çözüm emri | Bağımlılık |
|---|---|---|
| **S-072** | Derleme kapısı raporunu tek şemaya topla: `gate_id`, çalıştırılan komut, girdiler, exit, expected/actual, skipped, çıktı yolu. Boş `{}` summary = PASS sayılmasın. Kırık giriş fixture ayrı engel olarak işaretlensin. | S-039/043 |
| **S-075** | `uxgsl` pointer token yaşamını `owner/generation` üzerinde çöz; real DLL token ile uXBasic sanal/ham ptr ayrımı net olmalı. | S-056, S-094 |
| **S-076** | `SADD/STRPTR/WSTRPTR/LPTR/CODEPTR` sonuç türünü/sahiplik süresini tür tablosuna yaz; temporary STRING pointer ömrünü FFI çağrısının sonuna sabitle; `SETNEWOFFSET` ile pointer aritmetiği ayrı belirlenmeli. | S-030, S-056 |
| **S-078** | Tam sayıları kaynak tokenından parse et: 2^53 üstü tüm değerlerin `Double` ara durumu yasak; `&H/&O/&B` için tüm backend'lerde aynı tamsayı ayrıştırıcı. Tür genişliğiyle taşma politikası ayrı. | S-085 |
| **S-079** | `F80`: bellekte 10 bayt veri, dizi stride 16 bayt; `SIZEOF(type)` ve dizi adresleme ayrı değerler. Eksik backend fail-close veya destek, asla 8 bayta sessiz düşüş değil. | S-091/092 |
| **S-085** | JS: I64/U64 için BigInt; WASM: gerçek `i64` opcode ve ABI. `Number` içine sessiz dönüş, tür yazdırma ve FFI köprüleriyle birlikte ele alınmalı. | S-078, 089, 114 |
| **S-086** | Legacy `/` için sonuç türünü semantik kurala göre belirle; gerçek bölme F64, `\`/`IDIV` ayrı. `CDBL/CSNG` uygun runtime helper'a bağlansın; U64→F64 için 2^63 üstü unsigned dönüşüm korunmalı. | S-085 |
| **S-089** | AST I64/U64 değer tüketicilerinde `CInt`/I32 kırpma noktalarını tarayıp türlenmiş load/store/print kararı ver; her numeric kullanım için 32-bit normalizasyon yapılmaz. | S-078 |
| **S-090** | AST döngü yavaşlığında AST node adı/scope lookup/`ExecEvalNode` hotpath çağrı sayılarını ölç; önceden var olan indeks/registry'yi kullan. Ölçüm olmadan parser cache veya yeni yürütme motoru açma. | S-111 |
| **S-091** | `uxb_f80_to_str` dinamik/static linking sözleşmesi; S-538 sonrası yeni bağlayıcı planının durumunu kontrol et. F80 dönüş biçimini backendler arası tekleştir. | S-079 |
| **S-092** | AST F80 dizi hücresi 8-byte Double'a düşmesin; 10-byte değer, 16-byte hizalı stride ile ayrı temsil. Okuma/yazma/REDIM PRESERVE/VARPTR birlikte bağlanmalı. | S-079, S-056 |
| **S-094** | MemoryRef kalan her `VARPTR`/`REDIM`/`ERASE`/FFI/alias yolunda owner generation denetimini kullan; eski taşma yamasını tekrar etme. | S-056 |
| **S-096** | Dizi parametre tanımlayıcısı ve WASM array opcodes bağlansın. İlk boyut 24-byte MIR x64 sözleşmesi temel; WASM kendi adres alanında karşılık gelen layout taşımalı. | S-097/101/103 |
| **S-097** | Önceki turlardaki dizi sınır patch'lerini yeni kaynakta yinelenen kod üretimine karıştırma. İndeksli erişimde canlı descriptor kontrolü (legacy dahil) tek pointer/shape modeliyle yapılır. | S-096 |
| **S-101** | Önceki boş DIM/`LBOUND/UBOUND` yamalarını gerçek kaynakta tekrar arayıp eksik motoru tespit et, gereksiz parser yeniden yazımı yapma. | S-097 |
| **S-102** | Güncel derleyicinin ürettiği WASM çalıştırıcısı ile eski `dist/wasm` snapshot'ını karıştırma. WAT geçerli olması gerçek WASM davranış doğrulaması değildir. | S-072 |
| **S-103** | `TYPE[]` parametresinde eleman stride `TypeLayoutStrideOf`, alan adresi ve owner birlikte; native/legacy/JS/WASM eksikleri ayrı iş paketlerine ayrılmalı. | S-096/097 |
| **S-107** | Unicode code point ve çoklu kaynak ret sözleşmesi S-031 iterator ABI'ye bağlansın. | S-031/038 |
| **S-111** | İsim indeksi optimizasyonlarının gerçek performans ölçümü, semantik sonuç eşitliği ve memory invalidation planı. | S-090 |
| **S-112/113/114/115** | Kütüphane tipi metadata (manifest/operator/typed PTR), target-neutral ABI ve RATIONAL/özel matematik türleri çekirdek dışında tanımlanmalı; mevcut `LIBTYPE` altyapısı korunmalı. | S-041, S-085 |
| **S-117** | `build/<timestamp>` şişmesini varsayılan cache politika/kota/cleanup ile çöz, kullanıcı istemedikçe çalışma çıktısını silme. | S-072 |
| **S-118** | Yığın sınırı S-543 sonrası durumu yeni kaynakla ayır; aynı numaranın tarihsel başka kayıtlarla çakışması S-043 ile uzlaştırılmalı. | S-043 |

## En çok iş kapatacak beş ortak uygulama dalgası
1. **G1 Iterator:** S-031 → S-038/S-107/S-135.
2. **G2 MIR doğrulama ve koordinasyon:** S-034 → S-039/S-040/S-043/S-072.
3. **G3 Bellek/FFI:** S-036/S-056/S-075/S-076/S-094/S-096/S-097/S-101/S-103.
4. **G4 Sayısal temsil:** S-078/S-079/S-085/S-086/S-089/S-091/S-092.
5. **G5 Performans/altyapı:** S-090/S-111/S-117.

Uygulama sıralaması daima en küçük **kalan gerçek S** ile başlayacak; bağlı küçük S'ler önce, bağlı büyük S'ler referans olarak çözüme katılacak.
