# 8. Yordamlar ve işlevler

Bir işi adlandırıp tekrar tekrar kullanmak için **altprogram** yazarız. uXBasic'te iki türü vardır:

| | `SUB` (yordam) | `FUNCTION` (işlev) |
|---|---|---|
| Değer döndürür mü? | Hayır | **Evet** (`AS tip` ile tipi bildirilir) |
| İfade içinde kullanılır mı? | Hayır (`PRINT S()` hatadır) | Evet (`PRINT Kare(3)`) |
| Sonuç nasıl verilir? | — | `RETURN değer` (ya da işlev adına atama: `Kare = x * x`) |
| Erken çıkış | `RETURN` | `RETURN değer` |

## 8.1 Yazım

```basic
SUB Selam(ad AS STRING)
    PRINT "Merhaba "; ad
END SUB

FUNCTION Kare(x AS I32) AS I32
    RETURN x * x
END FUNCTION
```

* Çağrı: `Selam("Ayse")`, `PRINT Kare(5)`. **Her çağrıyı parantezle yazın.**
* `CALL Selam("Ayse")` yazımı da vardır; `CALL` ile parantez **zorunludur** (`CALL Selam` ayrıştırma hatasıdır).

> **Karar (Mete, 2026-10-12): parantezsiz çağrı bir dil özelliği değildir; çalışmamalı ve derleyici parantez istemelidir.**
>
> **G-YORDAM-6, derleyici sürümüne göre iki durumdur.** *20261007 ikilisinde* (bu kılavuzdaki örneklerin ölçüldüğü sürüm) karara aykırı **sessiz bir kusurdu (✖ SESSİZ)**: `Selam "Ayse"`, `Selam` ya da `Artir n` yazarsanız derleyici hata **vermez**, çağrı da **yapılmaz** (dört motorda çıktı yoktur, `BYREF` değişkeni değişmez, çıkış kodu 0); çok argümanlı `Topla 3, 4` ayrıştırma hatasıdır; `o.Selam` AST'de hata verir, MIR ve JS'te hiçbir şey yapmaz, x64'te derlenmez.
> *20261013 ve sonrası derlemelerde* (S-440, Codex) karar uygulanmıştır: parantezsiz çağrı yordam, işlev ve metot için dört motorda **ayrıştırmada reddedilir**: `UXB_CALL_PAREN_REQUIRED: CALL: missing ( after selam; use selam(...)` (çıkış 1). Bu kılavuzdaki her örnekte çağrılar zaten parantezlidir.
* Sonucu kullanılmayan işlev çağrısı deyim olarak yazılabilir: `Kare(5)`.
* `SUB`/`FUNCTION` için `DECLARE` önerilir; tanımdan önceki çağrıda da zorunlu değildir (Mete, 28 Ekim 2026; 8.5). Yazılmış bildirimlerin imza ve tanım tutarlılığı denetlenir.

{{ORNEK:06_rutin/sub_function|baslik=SUB ve FUNCTION}}

{{ORNEK:06_rutin/call|baslik=CALL}}

## 8.2 Parametreler

| Biçim | Anlamı | Not |
|---|---|---|
| `x AS I32` ya da `BYVAL x AS I32` | **Değerle**: yordam kopya alır, çağıranın değişkeni değişmez | Varsayılan |
| `BYREF x AS I32` | **Başvuruyla**: yordam çağıranın değişkenini değiştirir | Birden çok sonuç döndürmenin yolu |
| `a AS I32[]` | Dizi parametresi | Dizi her zaman başvuruyla geçer; `LBOUND`/`UBOUND` ile sınırlar okunur |
| `a AS Nokta[]` (kayıt dizisi parametresi) | Kayıt dizisini işleve vermek | ✖ SINIR (G-VERI-12): AST ve MIR'de çalışır (yazma çağırana görünür); x64 "array parameter ARR has unsupported element type" ile **derlemeyi reddeder**; JS derler ama yürütme anında `ARRAY_FIELD_STORE` ile durur. Alanları ayrı skaler dizilerde tutun |
| `y AS I32 = 7` | Varsayılan değerli parametre | ✖ Yoktur (`missing ) in signature`) |
| `p AS Nokta` / `BYREF p AS Nokta` (kayıt parametresi) | Kaydı işleve vermek | ✖ SINIR (G-VERI-6, G-VERI-2): değerle geçirilen kaydın alanları AST/MIR'de `0`, JS'te `nan` okunur, x64 derlemez; `BYREF` kayıt yalnız AST'de çalışır. **Alanları ayrı parametre** olarak verin (Bölüm 10) |

{{ORNEK:06_rutin/byref_byval|baslik=BYVAL ve BYREF}}

{{ORNEK:46_kv_yordam/byref_cikti|baslik=Orta düzey: BYREF ile bölüm ve kalanı birlikte döndürmek}}

{{ORNEK:46_kv_yordam/dizi_ortalama|baslik=Dizi parametresi: her alt sınırda çalışan ortalama}}

### Argüman sayısı ve tip denetimi

* **Eksik ya da fazla argüman** derleme hatasıdır: `no matching overload for P with 1 argument(s)`.
* Dar tipten geniş tipe geçiş (örn. `P(3)` ile `F64` parametre) serbesttir.
* **✖ SINIR (G-YORDAM-3, G-YORDAM-4):** Parametre tipine uymayan argümanlar bugün **sessizce kabul edilir**:
  `I32` parametreye metin vermek AST/MIR'de `0`, x64'te çöp değer üretir; `I32` parametreye `2.5` vermek AST/MIR'de `2`, x64'te `0` üretir.
  Atamada açık dönüşüm şart olduğu halde çağrıda aranmaması, "her şey açık" ilkesiyle çelişir; hedef bunların derleme hatası olmasıdır.
  Şimdilik `I32(x)` gibi dönüşümü **siz** yazın.

## 8.3 Dönüş değeri

* `RETURN değer` işlevi bitirir ve değeri verir. Değerin tipi, bildirilen dönüş tipine uymalıdır: `RETURN 2.5` yazıp işlevi `AS I32` bildirirseniz
  derleme hatası alırsınız (`assignment requires explicit cast TYPE_F64 to TYPE_I32`).
* `SUB`'dan erken çıkmak için değersiz `RETURN` veya `EXIT SUB` yazılır. 28 Ekim kaynak kabulünde `EXIT FUNCTION`, işlevin atanmış sonuç değişkenini döndürür; atama yoksa bildirilen tipin varsayılanı (sayıda0, STRING’de boş metin) döner. Yerel bir toplam değişkeni kendiliğinden sonuç olmaz. Yanlış yordam türü veya yordam dışı EXIT ortak semantik hatadır.
* **✖ SINIR (G-YORDAM-2, G-YORDAM-12):** `RETURN` hiç çalışmadan biten bir `FUNCTION` ya da değer döndüren `METHOD` AST ve MIR'de `0`, x64'te rastgele bir değer, JS'te `undefined` döndürür; WASM'da derlenmez, eski AST-x64'te son hesaplanan değeri verir. Eski AST-x64'te `F = değer` yazıp sonra başka deyim çalıştıran işlev de atanan değeri vermez. **Kaynakta düzeltildi** (2026-10-17, testler `function_result_zero`, `float_function_result`): işlevin sonuç değişkeni (işlev adı) türün sıfırıyla başlar; gövde `RETURN` olmadan biterse altı yolda bu değişken döner. Ölçüm ikilisinde her yolun `RETURN` ile bittiğinden emin olun.

## 8.4 Özyineleme

Bir işlev kendini çağırabilir. Her özyinelemeli işlevde **durma koşulu** olmalıdır; yoksa çağrı yığını taşar.

{{ORNEK:06_rutin/ozyineleme|baslik=Faktöriyel}}

{{ORNEK:46_kv_yordam/ebob_ekok|baslik=Orta düzey: Öklid algoritması}}

{{ORNEK:46_kv_yordam/hanoi|baslik=Orta düzey: Hanoi kuleleri (SUB ve FUNCTION birlikte)}}

{{ORNEK:46_kv_yordam/fibonacci_bellekli|baslik=Orta düzey: bellekli özyineleme}}

### Karşılıklı özyineleme

İki işlev birbirini çağırabilir. İleri imzayı `DECLARE` ile belirtmek okunabilirliği artırır, fakat son kurala göre zorunlu değildir (8.5).
Aşağıdaki örnek bildirimli biçimi gösterir:

{{ORNEK:46_kv_yordam/karsilikli_ozyineleme|baslik=DECLARE ile karşılıklı özyineleme}}

### Özyineleme derinliği sınırları

| Motor | Güvenli derinlik | Sınırı aşınca |
|---|---|---|
| AST | 100'den az (`20261014_0253`); **999** (kaynakta, `k1022i` ve sonrası) | Açık hata: `call stack limit exceeded` (1000. seviyede) |
| MIR | 50'den az (`20261014_0253`); **999** (kaynakta, `k1022i` ve sonrası) | `20261013_2333` ve öncesinde `Aborting : stack overflow` (FreeBASIC çalışma zamanı iletisi, çıkış kodu `4`); `20261014_0253`'te iletisiz erişim ihlali (çıkış kodu `-1073741819`, G-YORDAM-8, gerileme). Kaynakta (✔ kapandı, S-543): 1000. seviyede açık hata `MIR: call stack limit exceeded (depth 1000)` (çıkış 13) |
| x64 | Yaklaşık 8000 | **İletisiz çökme** (çıkış kodu `-1073741571`) |

**✔ Kapandı (G-YORDAM-8, S-543; kaynakta, `k1022i` ve sonrası):** AST ve MIR'ın çökmesi iki nedenliydi: Windows ana iş parçacığının varsayılan yığını küçüktü ve MIR'da hiç derinlik sayacı yoktu. Resmî derleme artık `-t 65536` (64 MB ana yığın) kullanır; AST ve MIR güvenli derinliği **işlemin gerçek yığın boyutundan** hesaplar (üst sınır 1000), bu yüzden eski bayraksız bir derleme çökmek yerine daha düşük bir sınırda temiz hata verir. Ölçüm: `T(999)` her iki yorumlayıcıda doğru (`499500`), `T(1000)` açık hata.

Çok derin özyineleme gereken işleri (ağaç gezme, büyük sayı toplama) **döngüyle** yazın. x64'ün çökmesi **✖ SINIR (G-YORDAM-5)** olarak izlenir; hedef,
yığın taşmasının her motorda aynı açık hatayı vermesidir.

## 8.5 `DECLARE`

`DECLARE FUNCTION Ad(parametreler) AS tip`, yordamın imzasını önceden bildirir:

```basic
DECLARE FUNCTION Iki(x AS I32) AS I32
```

**Son karar (Mete, 28 Ekim 2026): `DECLARE` önerilir, zorunlu değildir.** Bu kural tanımdan önceki çağrılar ve karşılıklı özyineleme için de geçerlidir. Bildirim yazmamak tek başına hata değildir. 15–17 Ekimdeki zorunlu ön bildirim kuralı bu kararla değiştirilmiştir.

{{ORNEK:06_rutin/declare_ileri|baslik=DECLARE ile ileri bildirim}}

| Durum | Güncel davranış |
|---|---|
| Tanım çağrıdan önce veya sonra, `DECLARE` yok | Geçerli yerel yordam çağrılır |
| Bildirim çağrıdan sonra yazılmış, tanımı mevcut | Yalnız kaynak sırası nedeniyle reddedilmez |
| Yazılmış bildirim ile tanımın tür/aktarım/dönüş imzası farklı | `declaration signature mismatch` hatası |
| Yerel bildirim var, aynı ad ve parametre sayısıyla tanımı yok | `UXB_DECLARE_MISSING_DEFINITION` hatası; çağrılmasa da geçerli |
| `LIB`, `ALIAS`, `CDECL` veya `STDCALL` ile dış C bildirimi | Yerel gövde aranmaz; FFI sözleşmesi ayrıca denetlenir |
| `NAMESPACE` ve `INCLUDE` ile gelen yordam | Aynı isteğe bağlılık ve imza denetimi geçerlidir |
| `CODEPTR` ile ileri başvuru | `DECLARE` eksikliği tek başına hata değildir; hedefin işlev işaretçisi desteği ayrıca gerekir |

**İyi uygulama:** Herkese açık veya başka dosyada tanımlanan yordamların imzasını `DECLARE` ile görünür tutun. Bu bir derleme zorunluluğu değildir. Yazılmış bildirim yanlışsa hata olmaya devam eder.

Görev ailelerinin `DECLARE THREAD/EVENT/PIPE/PARALEL` biçimleri S-395 kapsamında hedeftir; bugün parser bunları reddeder. Eklendiklerinde de bildirim isteğe bağlı olacak, yazılan imza tanımla uyuşacaktır. `OF SHADOW` bu değişiklikle eklenmemiştir.

Kabul: `tests/submitted_20261028/declare`, `tests/declare_siki`; compiler20'de yeni ileri çağrı/arity paketi50/50 ve eski karar testleri176/176. `neg_` adı taşıyan bazı dosyalar tarihsel adlarını korur; yeni kuralda gerçek başarılı çıktı beklerler. Eski başarısız denemeler raporlarda korunur.

## 8.6 `STATIC` yerel değişken

`STATIC` ile bildirilen yerel değişken ve diziler, yordam bitse de **değerini korur**:

{{ORNEK:06_rutin/static_yerel|baslik=Çağrılar arasında korunan sayaç}}

## 8.7 Aşırı yükleme (aynı adlı işlevler)

Aynı ad farklı **parametre sayılarıyla** kullanılabilir. Derleyici çağrıyı uygun yordamla ortak ön uçta bağlar; AST, MIR, native x64, eski AST-x64, JS ve WASM aynı seçimi çalıştırır. S-223 için arite ayrışması giderildi. Arite, parametre sayısıdır.

* `Topla(a)` ile `Topla(a,b)` ayrı gövdelerdir.
* Aynı parametre sayısında ikinci tanım `duplicate overload signature` hatasıdır; yalnız türü değiştirerek yeni bir overload açılmaz.
* Yazılmış `DECLARE`, karşılık gelen gövdeyle aynı imzaya sahip olmalıdır.
* Namespace nitelikli çağrılar, parametrenin yordamla aynı ad taşıması ve işlev-adı sonuç değişkeni de sınanmıştır.

**Parametreye varsayılan değer yazımı hâlâ yoktur** (G-YORDAM-10). Gerekiyorsa bir parametreli gövde iki parametreli gövdeyi sabit varsayılanla çağırabilir. Bu özellik, varsayılan argüman sözdiziminin uygulanması anlamına gelmez.

Kabul: `overload_binding`, `namespace_overloads` altı yolda ve `overload_tasks` iki gerçek native sağlayıcıda, compiler20 yeni50/50 paketinin içindedir.

## 8.8 Çağrıların iç içe kullanımı

Bir işlevin sonucu başka bir işlevin argümanı olabilir; `T(K(3), K(K(2)))` gibi. Boru işleci (`|>`) aynı zinciri soldan sağa yazar (Bölüm 6.6).

## 8.9 Benzerlerinden farkı

| İkili | Fark |
|---|---|
| `SUB` ve `FUNCTION` | Değer döndürmez / döndürür |
| `RETURN` ve `END` | `RETURN` yordamdan çıkar; `END` **programı** bitirir |
| `BYVAL` ve `BYREF` | Kopya / çağıranın değişkeni |
| `DIM` yerel ve `STATIC` yerel | Her çağrıda sıfırlanır / değeri korunur |
| `DECLARE FUNCTION` ve `FUNCTION` tanımı | Yalnız imza / imza + gövde |
| `CALL S(x)` ve `S(x)` | Aynı iş; `CALL` yazılsa da yazılmasa da **parantez şarttır**. `S x` (parantezsiz) 20261007'de çağrı **yapmaz** ve uyarmaz; 20261013 ve sonrasında `UXB_CALL_PAREN_REQUIRED` ile reddedilir (G-YORDAM-6) |
| Özyineleme ve döngü | Özyineleme bölüp çözmek için doğal; döngü derin tekrarda daha güvenli |
| Adlı işlev ve anonim işlev (lambda) | Yalnız adlı `FUNCTION` / `SUB` vardır. `FN(x) => x * 2` biçimi ayrıştırılamaz ("expression expected"); kapanış (closure) ve sözcüksel yakalama sözleşmesi tasarım izidir: ◇ HEDEF (G-HEDEF-26). İşlev değeri olarak yalnız `CODEPTR(F)` vardır ve gerçek adresi yalnız x64 verir (AST ve MIR "requires native x64", JS "pointer values are not available") |

## 8.10 Yordamlarla ilgili programlama kararları

* **Her çağrıyı parantezle yazın** (`Selam("Ayse")`, `Say()`, `o.Metot()`): parantezsiz çağrı 20261007'de sessizce hiçbir şey yapardı, 20261013 ve sonrasında derleme hatasıdır (G-YORDAM-6).
* Bir **değer üretiyorsanız `FUNCTION`**, yalnız bir iş yapıyorsanız `SUB` yazın. Birden çok sonuç gerekiyorsa **`BYREF` çıkış parametreleri** kullanın (`Bol(a, b, BYREF bolum, BYREF kalan)`).
* **Her işlevin her yolu `RETURN` ile bitsin** (G-YORDAM-2, G-YORDAM-12): `RETURN` çalışmadan biten işlev ölçüm ikilisinde AST/MIR'de `0`, x64'te rastgele değer verir (kaynakta düzeltildi). Güncel kaynakta erken çıkış için `RETURN`, `EXIT SUB` veya `EXIT FUNCTION` kullanılabilir.
* **Gövdesi boş rutin (`SUB Taslak() : END SUB`) ölçüm ikilisinde bozuktu** (✖ ÇÖKME, G-YORDAM-11): AST çöker, MIR, x64 ve JS çağrıyı bulamaz, eski AST-x64 boş sınıf rutinini derleyemez (WASM doğru). **Kaynakta düzeltildi** (2026-10-17, test `tests/oop_parity/empty_routine_bodies`); ölçüm ikilisinde taslak rutine bir deyim koyun (`DIM bos AS I32`).
* Argüman tipini **kendiniz dönüştürün** (`I32(x)`, `STR(n)`): tip uyuşmazlığı bugün çağrıda sessizce kabul edilir ve yanlış değer üretir (G-YORDAM-3, G-YORDAM-4).
* Parametreye varsayılan değer yazımı henüz yoktur; gerektiğinde aynı adlı, farklı parametre sayılı bir sarmalayıcı yordam kullanabilirsiniz (8.7).
* **Kaydı (`TYPE`) parametre olarak vermeyin**, kayıt döndürmeyin: alanları ayrı parametre ve `BYREF` çıkış olarak geçirin (G-VERI-6, G-VERI-3). Dizi parametresi her zaman başvuruyladır.
* Özyinelemeli işleve **durma koşulunu ilk satıra** yazın. Derinliği küçük tutun (`20261014_0253`: AST 100'den az, MIR 50'den az; kaynakta AST ve MIR 999; x64 yaklaşık 8000); derin işleri döngüyle yazın (G-YORDAM-5, G-YORDAM-8).
* İleri kullanılan veya karşılıklı özyinelemeli yordamların imzasını `DECLARE` ile belirtmeniz önerilir; eksikliği tek başına hata değildir (8.5).
* Çağrılar arasında durum saklamak için **`STATIC` yerel**; yalnız gerçekten paylaşılan durum için genel değişken kullanın.
* Yerleşik işlev adıyla aynı adlı işlev yazmayın (G-DIL-9); kütüphane işlev adlarıyla aynı adlı değişken tanımlamayın (G-KUT-5).
* Çağrıları iç içe yazabilirsiniz (`T(K(3), K(K(2)))`); okunaklılık için uzun zincirleri `|>` ile soldan sağa ya da ara değişkenlerle yazın.


### 21 Ekim — ortak sayısal çağrı argümanları (geliştirme adayı)

S-030 args4 adayında legacy native kullanıcı yordamının eager sayısal
argümanı tek ifade olarak, aynı semantik depo kimliklerinin kısa kilidi
altında hesaplanır. Kilit bırakılır, sonra yordam çağrılır. İç içe çağrı
sonuçlarının her biri çağrıya ait RBP geçicisinde tutulur; iç çağrı dış
önbelleği silmez. Ortak okumadan önce yapılması gereken çağrılar argüman
listesi genelinde önce yürütülür. INCDEC yazısının üzerinden çağrı taşınmaz.
İki işçinin beklemeli çağrısı, tek değerlendirme, F32/F64, yerel golgeleme
ve ortak değer tutarlılığı gerçek native yürütmeyle ölçülür.
Bu kabul BYREF'i değer kopyasına dönüştürmez: legacy'nin mevcut skaler
BYREF reddi (S-167-L), STRING/referans ömrü, koşullu/faulting ifadeler ve
genel alan/dizi çağrı argümanı snapshot kapsamı ayrıca açıktır. Aday9 sayısal dizi/alan INCDEC hedefini bir kez çözer; PROPERTY VALUE gerçek ilanlı tipiyle bağlanır. Bu dar kabul genel argüman sahipliği/ömür kabulü değildir (reports/s030_lvalue_20261021/SONUC.md). Genel AST sıra farkı S-161
ayrıca açık kalır. Kanıt reports/s030_args_20261021/SONUC.md.

### 28 Ekim — tipli erken dönüşün gerçek kabulü

Mete kararıyla EXIT FUNCTION, değersiz FUNCTION RETURN ve gövde sonundaki sonuç değişkeni aynı tipli sonucu kullanır. Dönüş değeri FINALLY başlamadan sabitlenir; metin NUL içerse ve FINALLY sonuç değişkenini değiştirse bile kaynak bırakma sonucu bozmaz. Kaynak bare RETURN, MIR’de GOSUB ayrımını korur; EXIT SUB/FUNCTION GOSUB dönüşü değildir. Compiler29 `tests/submitted_20261028/patch1` kabulü66/66 (altı motor), sayı/F64 varsayılanı/STRING/NUL/FINALLY ve yanlış kapsamı içerir. Önceki28 60/66 ham hata raporu korunur; geniş regresyon ayrıca sürüm bazlı raporlanır.
