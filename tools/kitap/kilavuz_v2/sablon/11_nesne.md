# 11. Nesne yönelimli programlama

**Nesne yönelimli programlama**, veriyi (alanlar) ve o veriyle çalışan kodu (metotlar) **sınıf** adı altında birleştirir. Sınıftan üretilen somut örneğe **nesne** denir.

## 11.1 Hızlı bakış

| Kavram | Anahtar sözcük | Ne işe yarar? | Durum |
|---|---|---|---|
| Sınıf | `CLASS` ... `END CLASS` | Alan + metot topluluğu | ✔ |
| Nesne oluşturma / silme | `NEW`, `DELETE` | Belleğe nesne ayırır / yıkıcıyı **gerçek sınıfa göre** çalıştırır, nesneyi ölü işaretler, değişkeni `NOTHING` yapar (11.2) | ✔ **Kaynakta** altı yolda aynı; ölçüm ikilisinde motorlar ayrışır (G-NESNE-20, G-NESNE-22, G-NESNE-23, G-NESNE-26) |
| Kurucu / yıkıcı | `CONSTRUCTOR`, `DESTRUCTOR` | Başlangıç ve temizlik kodu | ✔ **Kaynakta** altı yolda aynı (yıkıcı `DELETE` ile çalışır, sayısı ölçüm ikilisinde motora göre değişirdi: G-NESNE-23). Kalıtımda taban kurucusu kurucunun **ilk deyimidir**: `SUPER(değerler)` ya da derleyicinin eklediği parametresiz çağrı (11.4); ölçüm ikilisinde parametresiz taban kurucusu altı yolda çalışırdı, **parametreli** taban kurucusunda altı yol beş ayrı davranırdı (✖ FARK, G-NESNE-25) |
| Metot | `METHOD` ... `END METHOD` | Sınıfın işlevi | ✔ |
| Kendine başvuru | `THIS`, `ME` | Geçerli nesne | ✔ `THIS.m()` **doğrudan**, `ME.m()` ve niteliksiz `m()` **sanal** çağırır; altı yolda aynı (**kaynakta düzeltildi**, G-NESNE-24, G-NESNE-46; ölçüm ikilisinde AST üçünü de doğrudan, öbür motorlar üçünü de sanal çağırır) |
| Erişim belirteci | `PUBLIC`, `PRIVATE`, `PROTECTED` | Üyenin kimler tarafından kullanılacağı | ◐ (metotta denetlenir, alanda **denetlenmez**) |
| Kalıtım | `EXTENDS` | Başka sınıfın üyelerini devralma | ✔ |
| Sanal metot | `VIRTUAL`, `OVERRIDE` | Çalışma anında gerçek sınıfın metodunu seçme | ✔ |
| Üst sınıf çağrısı | `SUPER.Metot()`, kurucuda `SUPER(...)` | Devralınan metodu ya da kurucuyu çağırma | ✔ (`BASE` yoktur). Tabana kurucu çağrısı `SUPER(...)` **kaynakta** altı yolda çalışır (11.4); ölçüm ikilisinde yoktu (✖ G-NESNE-27) |
| Arayüz | `INTERFACE`, `IMPLEMENTS` | Uyulması gereken metot sözleşmesi | ✔ |
| Özellik | `PROPERTY ad AS tip GET SET` | Alan gibi görünen okuma/yazma | ◐ Kısa biçim ve örtük VALUE kullanan GET/SET bloğu; aday9 kanıtı 11.6 |
| Sihirli metot | `MAGIC ... END MAGIC` | Özel davranışlar: işleç, `TOSTRING` | ✔ |
| Soyut / son / mühürlü | `ABSTRACT`, `FINAL`, `SEALED` | Sınıf nitelikleri | ✖ Ölçüm ikilisinde (`20261014_0253`) ayrıştırılamaz (G-NESNE-6, kök neden G-NESNE-38); **kaynakta düzeltildi**, yeni ikilide ✔ |
| Değişmezlik niteleyicileri | `READONLY`, `IMMUTABLE` (alana yazma zorlanır: AST'de çalışma anı, MIR ve x64'te derleme hatası), `MUTABLE` | Alanın değişip değişmeyeceği | ✔ |
| Erişim bölümleri | `RESTRICTED`, `FRIEND liste` | `RESTRICTED` bölümü kabul edilir ama yalnız AST'de metot çağrısında zorlanır; `FRIEND` bir arkadaş listesi ister ve `PUBLIC` bölümünde yazılamaz | ◐ FARK (G-NESNE-19) |
| Statik metot | `STATIC METHOD` | Nesnesiz çağrılan metot (`Say.Topla(3, 4)`) | ✔ Altı yolda aynı (**kaynakta düzeltildi**: ölçüm ikilisinde MIR argümanları kaydırır, JS `nan` yazar, eski AST-x64 derlemez; G-NESNE-49 … G-NESNE-56, 11.2) |
| Statik alan | `STATIC` alan | Nesnesiz alan | ✖ Motorlar farklı (G-NESNE-1) |
| Karışım | `MIXIN` | Kod paylaşımı | ◐ Sınıf gövdesinde **tek** `MIXIN Sinif` altı yolda ✔; iki karışım, `EXTENDS` ile birlikte karışım ve `MIXIN … END MIXIN` bloğu ✖ (G-NESNE-6, G-HEDEF-39) |
| Çoklu kalıtım | `EXTENDS A, B` | Birden çok tabandan devralma | ✖ Yok (altı yolda ayrıştırma hatası); 15 Eylül tasarımı bilerek dışarıda bırakmıştı, **Mete'nin 2026-10-15 kararıyla istenir, 2026-10-16'da B (gerçek çoklu kalıtım) seçildi** ve çakışmayı anahtar sözcüklerle çözen tasarım yazıldı (11.12, 11.13; G-NESNE-30, G-HEDEF-40) |
| Arayüz mirası, iç içe sınıf, sınıf sabiti, arayüzde gövdeli metot, kurucu aşırı yükleme | `INTERFACE IB EXTENDS IA`, sınıf içinde `CLASS` ve `CONST` … | Zengin OOP yetenekleri | ✖ Yok (G-NESNE-31 … G-NESNE-35; 11.12) |
| Genel tipler, `USES`, `DECORATOR`, geçişli immutable, weak/döngü referansı | `Polynomial<F64>` gibi | İleri OOP | ✖ ◇ HEDEF (G-HEDEF-4, G-HEDEF-25; ayrıntı 11.10) |
| `PROPERTY` blok biçimi | `PROPERTY Ad AS T GET … END GET SET … END SET` | Okuma/yazma mantığı olan özellik; SET içinde tipli VALUE | ◐ Aday9 gerçek blok yürütmesi doğrulandı; adlandırılmış `SET(v)` hâlâ HEDEF (G-HEDEF-3, 11.6) |
| Üst katman | `CLAZZ DATA … DERIVE …` | Sınıf kodu üreten üst yüzey | ✖ ◇ HEDEF, yalnız dış araç var (G-HEDEF-2, Bölüm 16.9) |

## 11.2 Sınıf, alan, metot, kurucu

```basic
CLASS Nokta
    PUBLIC
    DIM x AS I32
    DIM y AS I32
    CONSTRUCTOR(ax AS I32, ay AS I32)
        x = ax
        y = ay
    END CONSTRUCTOR
END CLASS

DIM p AS Nokta = NEW Nokta(3, 4)
```

* `DIM d AS Sinif = NEW Sinif(...)` ile oluşturulur. **`DIM` satırında başlangıç değeri ölçüm ikilisinde `NEW` olmak zorundadır**; farklı bir nesne atamak için ayrı satır yazılır (G-NESNE-45). **Kaynakta düzeltildi:** fabrika işlevi, başka değişken ya da `MAGIC` işleç sonucu da başlangıç değeri olabilir ve tür derleme zamanında sınanır.
* **Sınıf adı ve değişken adı aynı ad uzayındadır**: `CLASS K` varken `DIM k AS K` yazılamaz. Derleyici `variable K conflicts with CLASS K` der. Değişkene farklı ad verin.
* Boş bırakılan nesne değişkenine (`DIM k AS Kutu`) alan erişimi **çalışma anı hatasıdır**: `field access on a null object reference` (AST, x64 ve eski AST-x64 böyle durur). **İki kusur** kaynakta düzeltildi ama bu kılavuzun ölçüm ikilisinde (`20261014_0253`) hâlâ geçerlidir: **MIR**, programda başka bir nesne varsa boş başvuruyu **programın ilk nesnesine** çözer (okuma onun alanını verir, yazma onu bozar; ✖ SESSİZ, G-NESNE-37) ve **JS** alan okumada hata vermeyip `undefined` yazdırır (G-HATA-6, G-JS-16).
* Aynı sınıfta aynı adlı iki metot (aşırı yükleme) `duplicate member name` ile **reddedilir**.
* **Her üyenin parametreleri ve yerel değişkenleri o üyeye özeldir.** Aynı sınıfın iki metodunda aynı adlı ama farklı tipli parametre ya da yerel değişken kullanabilirsiniz (`METHOD SetS(v AS STRING)` ve `METHOD SetF(v AS F64)`), bir metodun adı başka bir metodun parametresiyle aynı olabilir (`Deger()` ile `Kat(deger AS I32)`), kurucunun ve bir metodun parametresi aynı ada farklı tipe sahip olabilir; altı yolda aynı çalışır. **Ölçüm ikilisinde** (`20261014_0253`) bunların hepsi geçerli programı reddettirirdi: üyeler tek sembol kapsamını paylaşıyordu, ikinci üyenin `v` parametresi birincinin tipini alıyordu («UXB_MIXED_STRING_NUMERIC», «assignment requires explicit cast TYPE_F64 to TYPE_I32», G-NESNE-16) ve bir yöntemin adı başka bir yöntemin parametresiyle çakışınca sonuç bildirim sırasına bağlıydı («numeric operands required», G-NESNE-57). **Kaynakta düzeltildi** (2026-10-17, testler `member_scope_*`); ölçüm ikilisinde parametrelere ve yerellere üye başına farklı ad verin.
* **Parametre adını işlevin kendi adıyla aynı seçmeyin** (`FUNCTION Topla(topla AS I32)`): işlevin adı BASIC'te sonuç değişkenidir. Parametre kazanır; ölçüm ikilisinde AST parametreyi çağrı başında sıfırlar (`Topla(4)` → `1`, ✖ SESSİZ, G-YORDAM-13). **Kaynakta düzeltildi** (test `param_named_like_routine`).
* **Parametreli metot JS'te parametresini göremez** (✖ SESSİZ, G-JS-13, kök neden G-JS-15): her `METHOD` çağrısında argümanlar çağrılana ulaşmaz, parametre `undefined` olur; bu yüzden `deger = deger + d` `nan`, metot içinde `PRINT d` `undefined` verir (alana yazmak kendi başına bozuk değildir: kurucuda yazma ve dışarıdan `nesne.alan = …` çalışır). **Kaynakta düzeltildi** (2026-10-16, test: `tests/oop_parity/method_args`); ölçüm ikilisinde hâlâ geçerlidir.
* **Hiç yazılmamış alan sıfırdan başlar** (sayı `0`, metin boş): AST, MIR, x64, WASM ve eski AST-x64'te öyledir. **JS ölçüm ikilisinde `undefined` okur** (✖ SESSİZ, G-JS-17): `x.n = x.n + 1` `nan` olur. **Kaynakta düzeltildi** (2026-10-17, test `tests/oop_parity/field_default_zero`); ölçüm ikilisinde alanı kurucuda başlatın.
* **Sınıfın `BOOLEAN` alanını `STR` ile yazdırmak AST'de `255` verir** (G-NESNE-17; MIR, x64 ve JS `-1`). Mantık değerini `IF alan THEN …` ile sınayın.
* **Sınıf alanı olarak başka bir sınıf, `TYPE` ya da dizi** kullanımının sınırları vardır: nesne alanı `0` okunur (G-NESNE-10), `TYPE` alanına metot içinden erişim MIR/JS'te yanlış, x64'te derlenmez (G-NESNE-11), dizi alanı metot içinde reddedilir (G-NESNE-12). Ayrıntı: Bölüm 22.4.

* **`CALL` ile metot çağırmak:** Metodun içinde `CALL Yaz()`, `CALL ME.Yaz()`, `CALL THIS.Yaz()`, dışarıdan `CALL x.Yaz()` ve parantezli `Yaz()`, `ME.Yaz()`, `x.Yaz()` aynı çağrıdır; altı yolda aynı sonucu verir. **Ölçüm ikilisinde** bir metodun KENDİ sınıfının metodunu `CALL` ile çağırması AST, MIR, native x64 ve JS'te çalışmaz; AST `CALL ME.Yaz()` için **sessizce `0` yazar**, WASM çağrıyı hiçbir şey yazmadan atlar (✖ SESSİZ, G-NESNE-48). **Kaynakta düzeltildi** (2026-10-17, test `tests/oop_parity/call_statement_forms`).
* **Metodun `BYREF` parametresi** (`METHOD Artir(BYREF n AS I32)`) çağıranın değişkenini değiştirir: `x.Artir(k)` iki kez çağrılınca `k` `5`ten `7` olur (AST, MIR, native x64, JS). WASM ve eski AST-x64 `BYREF` parametreyi **açık iletiyle reddeder** (G-WASM-12, S-167-L). **Ölçüm ikilisinde** JS bu çağrıda «Cannot read properties of undefined (reading 'value')» ile çöker (✖ FARK, G-JS-18); **kaynakta düzeltildi** (test `method_byref_param`).

{{ORNEK:07_yapi/class_new|baslik=CLASS, NEW ve METHOD}}

{{ORNEK:07_yapi/constructor_destructor|baslik=Kurucu, yıkıcı ve DELETE}}

### Nesnenin ömrü: `NEW`, `DELETE` ve yıkıcı

Bir nesne `NEW` ile doğar ve **yalnız `DELETE` ile yok edilir.** Dil nesneyi sizin yerinize yok etmez: bir yordam ya da program bitince kalan nesnelerin yıkıcısı **çalışmaz** (altı yolda aynı). Dosya, bellek ya da tutamaç tutan sınıflarda her `NEW` için bir `DELETE` yazın.

`DELETE x` şunları yapar (**kaynakta** altı yolda aynı; testler `tests/oop_parity/delete_*`):

1. Yıkıcıyı nesnenin **gerçek** sınıfından başlatır; **türetilmişten tabana** doğru, **bir kez** çalıştırır. Değişkeni taban sınıf ya da arayüz tipiyle bildirmiş olmanız fark etmez (`DIM x AS A = NEW B()` ardından `DELETE x`: önce `B`'nin, sonra `A`'nın yıkıcısı). Parametre olarak gelen değişkeni de silebilirsiniz (`SUB Kapat(p AS A)` içinde `DELETE p`).
2. `x` değişkenini **`NOTHING`** yapar (`IF x = NOTHING THEN …` doğru olur).
3. Nesneyi **ölü** işaretler. Ölü nesneye başka bir adla (`b = a`, `DELETE a`, sonra `b.v` ya da `b.Metot()`) erişmek altı yolda aynı hatayla durur (`… on a null object reference`); eski değer sessizce okunmaz. `b` değişkeni `NOTHING` **olmaz** (hâlâ o ölü nesneyi gösterir), ama `DELETE b` hiçbir şey yapmaz.
4. Boş (`NOTHING`) ya da zaten ölü bir hedefe `DELETE` **etkisizdir**: ikinci `DELETE` yıkıcıyı yeniden çalıştırmaz.
5. Hedef bir değişken, bir parametre ya da **bir nesnenin alanı** olabilir (`DELETE sahip.cocuk`; sınıfın kendi gövdesinde `DELETE cocuk`); alan da `NOTHING` olur (G-NESNE-59). Alan yolu bir değişkenle (ya da `THIS`) başlayıp alanlarla sürmelidir; yolda çağrı ya da indeks olamaz, çünkü iki kez değerlendirilirdi. Alanın tipi sınıf, arayüz ya da `OBJECT` olmalıdır. **Dizi elemanı silinemez** (`DELETE d(0)` derleme hatasıdır; G-NESNE-61).
6. Yıkıcının içinde, yıkılmakta olan nesnenin kendisini (genel bir değişkenle) tekrar `DELETE` etmek etkisizdir; yıkıcı sonsuza dek yinelenmez (G-NESNE-60). Yıkıcı bitene dek nesne okunabilir kalır.

```basic
CLASS Cocuk
    PUBLIC
    DESTRUCTOR()
        PRINT 5
    END DESTRUCTOR
END CLASS
CLASS Ebeveyn
    PUBLIC
    DIM c AS Cocuk
    DESTRUCTOR()
        PRINT 7
        DELETE c            ' ebeveyn, sahip olduğu alt nesneyi de bırakır
        PRINT 8
    END DESTRUCTOR
END CLASS
DIM e AS Ebeveyn = NEW Ebeveyn()
e.c = NEW Cocuk()
DELETE e
PRINT 9
```

Sonuç `7`, `5`, `8`, `9` olur (test `delete_child_in_destructor`, altı yolda). **Bellek `DELETE`'te sisteme geri verilmez:** nesnenin bloğu yerinde kalır, yalnız ölü işaretlenir; böylece ikinci bir adla eski nesneye bakan kod, başkasına verilmiş belleği okumak yerine hata alır. Belleğin gerçekten geri kazanılması ayrı bir iştir (nesil denetimli tutamaç, ◇ HEDEF).

**Ölçüm ikilisinde (`20261014_0253`) bunların hiçbiri böyle değildi.** `DELETE` yalnız «değişkenin **bildirilen** tipinin yıkıcı zincirini çağır, değişkene 0 yaz» idi: taban tipli değişkenle silmek türetilmiş yıkıcıyı AST dışında beş yolda atlardı (✖ FARK, G-NESNE-26); ikinci `DELETE` yıkıcıyı AST ve eski AST-x64 dışında yeniden çalıştırırdı, program sonunda yalnız AST `DELETE` edilmemiş genel nesnelerin yıkıcısını ters sırayla çalıştırırdı (✖ FARK, G-NESNE-23); silinen nesneyi okumak MIR'de eski değeri ya da, silinen nesne programın ilk nesnesi değilse, **başka bir nesnenin alanını** verirdi, JS `undefined` yazardı (✖ SESSİZ, G-NESNE-20, G-NESNE-37); ikinci bir adla erişim altı yolda da hata vermezdi (✖ SESSİZ, G-NESNE-22); yıkıcının içinde aynı nesneyi `DELETE` etmek AST ve eski AST-x64'te sonsuz yineleme olurdu (✖ ÇÖKME, G-NESNE-60); nesne alanı ve arayüz tipli değişken silinemezdi (G-NESNE-59). Bunlar **kaynakta düzeltildi** (2026-10-17, S-574); kılavuz yeni ikiliyle yeniden ölçülene kadar ölçüm ikilisinde hâlâ geçerlidir. Bu ikilide `DELETE`'ten sonra değişkeni, hatta nesneyi hiç kullanmayın ve her nesneyi tam bir kez, yarattığınız sınıfın tipiyle tutup `DELETE` edin.

### Nesne ataması referanstır

`b = a` nesneyi kopyalamaz, aynı nesneye ikinci bir ad verir. Kopya için yeni nesne üretip alanları kopyalayın:

{{ORNEK:49_kv_nesne/nesne_referansi|baslik=Referans ve kopya}}

### Statik metot: nesne olmadan çağrılan metot

`STATIC METHOD` bir nesneye bağlı değildir; sınıf adıyla çağrılır (`Say.Topla(3, 4)`). Bu yüzden `THIS`, `ME` ve nesnenin alanları yoktur. Aynı sınıfın başka bir statik metodu, adı yeterli olsun diye, niteliksiz yazılabilir:

```basic
CLASS Say
    PUBLIC
    STATIC METHOD Topla(a AS I32, b AS I32) AS I32
        RETURN a + b
    END METHOD
    STATIC METHOD Kare(n AS I32) AS I32
        RETURN n * n
    END METHOD
    STATIC METHOD KareToplam(a AS I32, b AS I32) AS I32
        RETURN Topla(Kare(a), Kare(b))
    END METHOD
END CLASS

PRINT Say.Topla(3, 4)
PRINT Say.KareToplam(3, 4)
```

Bu program altı yolda `7` ve `25` yazar (kaynakta düzeltilmiş ikiliyle; ölçüm ikilisinde `KareToplam` içindeki niteliksiz çağrılar hiçbir motorda çalışmaz, G-NESNE-53).

| Konu | Durum |
|---|---|
| Statik metodu sınıf adıyla çağırmak: `Say.Topla(3, 4)` | ✔ altı yolda aynı. Ölçüm ikilisinde AST ve native x64 doğru; **MIR argümanları bir yer kaydırır** (`Say.Topla(3, 4)` → `3`, `Say.Fark(20, 5, 3)` → `-25`; ✖ SESSİZ, G-NESNE-50), JS `nan` yazar (G-JS-15), eski AST-x64 derlemez (G-NESNE-49). **Kaynakta düzeltildi** (test `static_method_calls`) |
| Türemiş sınıf adıyla: `Alt.Iki()` (`Iki` tabanda) | ✔ altı yolda aynı |
| Aynı sınıfın içinden niteliksiz: `Topla(1, 2)`, `CALL Yaz(2)`, özyineleme `Fakt(k - 1)` | ✔ `Sınıf.Metot(...)` gibi çağrılır; örnek metodun içinden de, türemiş sınıfın metodundan da. **Ölçüm ikilisinde hiçbir motorda çalışmaz** (WASM **sessizce yanlış** değer verir; ✖ SESSİZ, G-NESNE-53). **Kaynakta düzeltildi** (testler `static_bare_calls`, `static_call_statement`) |
| Nesne değişkeniyle: `x.Iki()` | ✔ nesne geçirilmez (Java gibi). Ölçüm ikilisinde native x64 «arg count mismatch» ile derlemez (✖ AÇIK, G-NESNE-54). **Kaynakta düzeltildi** (test `static_via_object_variable`) |
| Statik metot içinde örnek alanını ya da örnek metodu adıyla yazmak | ✖ **derleme hatası** (`STATIC METHOD SAY.OKU cannot use instance field N`): statik metodun nesnesi yoktur. Ölçüm ikilisinde hata vermez; AST çalışma anı hatası, MIR `0`, native x64 çöp sayı, JS `undefined` (✖ SESSİZ, G-NESNE-51). **Kaynakta düzeltildi** (testler `neg_static_uses_instance_field`, `neg_static_calls_instance_method`). Parametre, yerel değişken ve program düzeyindeki aynı adlı genel değişken adı gölgeler (`static_name_resolution`) |
| Örnek metodu sınıf adıyla çağırmak: `Say.Dort()` | ✖ **derleme hatası**, altı yolda aynı ileti. Ölçüm ikilisinde yalnız AST çalıştırırdı (✖ FARK, G-NESNE-52). **Kaynakta düzeltildi** (testler `neg_instance_method_via_class_name`, `neg_class_name_unknown_method`) |
| `BYREF` parametre | ◐ AST, MIR, native x64, JS ✔; WASM ve eski AST-x64 açık ret. Ölçüm ikilisinde native x64 **çöker** (erişim ihlali; ✖ ÇÖKME, G-NESNE-56). **Kaynakta düzeltildi** (test `static_method_byref`) |
| Metin döndüren statik metot | ✔ (WASM metin yazamaz). Eski AST-x64 sonucu `PRINT` ile sayı olarak yazardı (G-NESNE-55, S-603 düzelince göründü). **Kaynakta düzeltildi** (test `static_method_string_result`) |
| Statik **alan** (sınıfta `STATIC sayac AS I32`) | ✖ motorlara göre değişir (G-NESNE-1); statik metot bundan bağımsızdır |

## 11.3 Erişim: `PUBLIC`, `PRIVATE`, `PROTECTED`

`PUBLIC`/`PRIVATE`/`PROTECTED` satırı, kendinden sonra gelen üyelerin erişimini belirler. **Metotlar için denetim vardır**: `PRIVATE` metodu sınıfın dışından çağırırsanız
`PRIVATE method KUTU.GIZLI cannot be called from outside its class` derleme hatasını alırsınız.

{{ORNEK:08_erisim/public_private|baslik=PRIVATE metodu yalnız sınıf içinden çağrılır}}

> **✖ SINIR (G-NESNE-2):** `PRIVATE` ve `PROTECTED` **alanlara** dışarıdan erişim bugün **denetlenmez** (`k.gizli = 5` sessizce çalışır). Alanları sınıfın içinden `PUBLIC` metotlarla
> yönetmek iyi alışkanlıktır; ama dilin sizi korumasına güvenmeyin.

## 11.4 Kalıtım ve çok biçimlilik

`CLASS Cocuk EXTENDS Ata` ile alt sınıf, üst sınıfın üyelerini devralır. `VIRTUAL` metot alt sınıfta `OVERRIDE` ile yeniden yazılabilir. Taban tipte bir değişken
türemiş nesneyi tutabilir; çağrıda **gerçek sınıfın** metodu çalışır. Üst sınıfın metodunu çağırmak için `SUPER.Ad()` yazılır.

{{ORNEK:07_yapi/class_miras|baslik=EXTENDS, VIRTUAL, OVERRIDE}}

{{ORNEK:49_kv_nesne/sekil_polimorfizm|baslik=Orta düzey: üç seviyeli kalıtım ve çok biçimlilik}}

| Konu | Durum |
|---|---|
| `SUPER.Ad()` | ✔ |
| `BASE.Ad()` | ✖ Yoktur (`unknown symbol: base`) |
| Orta sınıfın `OVERRIDE`'ını alt-alt sınıfta yeniden yazmadan kullanmak | ✖ SINIR (G-NESNE-7): MIR `MIR method target not found: C1_F` verir. Alt-alt sınıfta metodu yeniden yazın |
| Bir metotta **iki F64 alanı aynı ifadede** okumak, x64'te | ✖ SESSİZ (G-NESNE-43, G-NESNE-8): `RETURN k * k` ya da `RETURN k + k` `0`/çöp verir; sanal olmak şart değildir, tek başına sanal F64 metot doğrudur. Alanı önce yerel değişkene kopyalayın (`DIM a AS F64 = k`). **Kaynakta düzeltildi** (kök neden: üye okumasının kayan nokta türü bilinmiyordu; test `f64_field_arith`), ölçüm ikilisinde hâlâ geçerlidir. Ondalıklı **alana tamsayı sabiti** (`d.en = 3`) yazmak da x64'te çöp üretir; `3.0` yazın |
| `INSTANCEOF(nesne, Sinif)` | ✖ Yalnız AST'de |
| Nesne dizisi (`DIM d(1) AS Sinif`) | ◐ Eski ölçüm ikilisinin G-NESNE-61 sonuçları güncel kabul değildir. Aday9 tek/çok boyutlu CLASS dizisi alanında indeksin bir kez değerlendirilmesini ve gerçek nesneye INCDEC yazısını AST/MIR/iki native motorda doğrular (`class_index_once`, `multidim_class`). Alias ve NULL/DELETE alan denetimleri de çekirdekte ölçülür. Bütün metot/dizi/JS/WASM bileşimleri bu dar kanıttan çıkarılamaz. CLASS görev paylaşımı S-146 adım5 ayrıca açıktır; rapor `reports/s030_lvalue_20261021/SONUC.md` |
| Yöntem zinciri (`RETURN THIS` ile kendi tipini döndürmek) | ✖ (G-NESNE-5): `explicit cast TYPE_OBJECT to ...` |
| Taban sınıfın kurucusu (`CLASS A`, `CLASS B EXTENDS A`, `NEW B()`) | ✔ **Kaynakta düzeltildi (G-NESNE-25):** altı yolda önce tabanın, sonra türetilmişin kurucusu çalışır (üç seviyede her kurucu bir sayı yazarsa `1 2 3`; yıkıcılar `3 2 1`); türetilmiş kurucu yoksa derleyici tabanı kuran boş bir kurucu ekler; ayrıntı «Tabanın kurucusu» alt bölümünde. **Ölçüm ikilisinde** parametresiz zincir altı yolda çalışırdı (türetilmiş sınıfın kendi kurucusu yoksa MIR çalıştırmıyordu), **parametreli** tabanda altı yol beş ayrı davranırdı: türetilmiş kurucu yokken `NEW D(7)` x64 ve JS'te `x = 7`, ötekilerde `0` bırakırdı; türetilmiş sınıfın kendi parametresiz kurucusu varsa AST, WASM ve eski AST-x64 tabanı çalıştırmaz (`0`), MIR çalışma anında, x64 derlemede durur, JS `undefined` yazardı |
| `SUPER(değer)` ile tabana kurucu çağrısı | ✔ **Kaynakta düzeltildi (G-NESNE-27):** kurucunun ilk deyimi olarak altı yolda çalışır; yanlış argüman sayısı, ilk deyim olmaması ve tabansız sınıf derleme hatasıdır. **Ölçüm ikilisinde** yoktu: AST `MAGIC_CALL missing`, MIR kurucu argüman sayısı hatası, x64 derlemez, JS yürütme anında durur; **WASM ve eski AST-x64 hata vermeden yok sayardı** (`0`) |
| Taban sınıf metodunun içinden `Value()`, `THIS.Value()`, `ME.Value()` | ✔ **Kaynakta düzeltildi (G-NESNE-24, G-NESNE-46):** `THIS.Value()` taban uygulamasını (`10`) doğrudan, `ME.Value()` ve niteliksiz `Value()` türetilmiş geçersiz kılmayı (`20`) sanal çağırır; altı yolda aynı. **Ölçüm ikilisinde (`20261014_0253`)** AST üçünde de taban uygulamasını (`10`), öbür beş motor üçünde de türetilmiş geçersiz kılmayı (`20`) çağırır. Dışarıdan `c.Value()` her zaman `20` verir |
| Taban tipli değişkenle `DELETE` (`DIM x AS A = NEW B()`, `DELETE x`) | ✔ **Kaynakta düzeltildi (G-NESNE-26):** altı yolda önce `B.dtor`, sonra `A.dtor` (11.2). **Ölçüm ikilisinde** AST böyle yapar; MIR, x64, JS, WASM ve eski AST-x64 yalnız `A.dtor` çalıştırır, türetilmiş yıkıcı atlanır |
| Aynı adlı alanı taban ve türetilmiş sınıfta yinelemek | ✔ Altı yolda `semantic: CLASS field hides inherited member …` ile **reddedilir** (kapandı; G-NESNE-28, test `neg_inherited_field_hiding`) |
| Kurucuda ve yıkıcıda metot çağrısı | ✔ **Kaynakta düzeltildi (G-NESNE-40):** **sanal** bir `m` için `ME.m()` ve niteliksiz `m()` derleme hatasıdır (altı yolda «ME virtual method call is not allowed in CONSTRUCTOR» / «… DESTRUCTOR»); `THIS.m()` (doğrudan, kurucunun kendi sınıfının uygulaması) ve **sanal olmayan** her biçim serbesttir. **Ölçüm ikilisinde** yalnız açık `ME.` öneki reddedilirdi (sanal olmayanı da), `THIS.Sanal()` ve niteliksiz `Sanal()` kabul edilir ve motorlar ayrışırdı (AST `1`, x64, JS, WASM ve eski AST-x64 `2`, **MIR hiçbir şey yazmazdı**) |
| Parametreli tabanı `SUPER(...)` olmadan kurmak | ✔ **Kaynakta düzeltildi (G-NESNE-28, G-NESNE-25):** derleme hatası `UXB_BASE_CTOR_REQUIRED` (altı yolda aynı). **Ölçüm ikilisinde** hata vermezdi (✖ SESSİZ) |
| `ABSTRACT CLASS`, `FINAL CLASS`, `SEALED CLASS` | ✖ Ölçüm ikilisinde ayrıştırılamaz (G-NESNE-38). Kaynakta düzeltildi: soyut sınıfa `NEW` ve `FINAL`/`SEALED` sınıfı türetmek derleme hatasıdır, soyut tipli değişken türemiş nesneyi tutabilir |
| Bir işlevin/`MAGIC` işlecin döndürdüğü nesneleri art arda saklamak (`x = Yap(2)`, `y = Yap(3)`) ya da işleç sonucunu zincirlemek (`a = a * b`) | ✖ SINIR (G-NESNE-9): AST iki sonucu aynı nesneye bağlar (`3 3`); MIR ve x64 doğru (`2 3`). İşleç sonucunu hemen kullanın, nesneleri `NEW Sinif(...)` ile yaratın |

### Tabanın kurucusu: `SUPER(...)`

Türetilmiş bir sınıfın nesnesi kurulurken önce **tabanın kısmı**, sonra türetilmiş kısım kurulur. Bunu kurucunun **ilk deyimi** yapar:

* `SUPER(değerler)` tabanın kurucusunu **bu nesne üzerinde** çalıştırır; taban kurucusu parametre istiyorsa değerleri siz verirsiniz (sayısı tabanın parametre sayısıyla aynı olmalıdır). `SUPER(...)` kurucunun **ilk deyimi** olmak zorundadır; başka bir yerde ya da bir metotta yazmak derleme hatasıdır.
* `SUPER(...)` yazmazsanız derleyici tabanın **parametresiz** kurucusunu sizin yerinize ilk satıra ekler. Taban kurucusu parametre istiyorsa bu bir **derleme hatasıdır** (`UXB_BASE_CTOR_REQUIRED`): `SUPER(...)` yazmak zorundasınız.
* Türetilmiş sınıfın kurucusu hiç yoksa ve atalarından birinin kurucusu varsa, derleyici ona yalnızca tabanı kuran boş bir kurucu ekler (taban parametre istiyorsa yine `UXB_BASE_CTOR_REQUIRED`). Atalarının hiçbirinin kurucusu yoksa `SUPER()` (argümansız) yazmak zararsızdır.
* `NEW` yalnız yarattığı sınıfın kurucusunu çağırır; tabanları o kurucu kurar. `NEW` argümanlarının sayısı kurucunun parametre sayısına **eşit** olmalıdır (G-NESNE-62); kurucusu olmayan sınıfa argüman verilemez.

```basic
CLASS Ata
    PUBLIC
    DIM x AS I32
    CONSTRUCTOR(pa AS I32)
        x = pa
        PRINT 1
    END CONSTRUCTOR
END CLASS
CLASS Cocuk EXTENDS Ata
    PUBLIC
    DIM y AS I32
    CONSTRUCTOR(pb AS I32)
        SUPER(pb * 2)
        y = pb
        PRINT 2
    END CONSTRUCTOR
END CLASS
DIM p AS Cocuk = NEW Cocuk(4)
PRINT p.x
PRINT p.y
```

Sonuç `1`, `2`, `8`, `4` olur (test `super_ctor_args`; üç düzeyli zincir `super_ctor_three_levels`, örtük çağrı `super_ctor_implicit_parameterless`, kurucusuz ara sınıf `super_ctor_ctorless_middle`; altı yolda). Olumsuz tanı testleri `neg_super_ctor_*` ve `neg_new_args_*`. Bu sözleşme tasarımdaki Java kuralını izler (`UXB_S485_OOP_BASE_CONSTRUCTOR_CHAIN_20261013_TR.md`, OOP planı §9); çoklu kalıtımdaki karşılığı `SUPER[Taban](...)` ◇ HEDEF'tir (11.13).

**Ölçüm ikilisinde (`20261014_0253`) böyle değildi.** Her motor tabanları `NEW` sırasında kendisi gezerdi ve yalnız **parametresiz** tabanları çalıştırırdı (JS ve WASM çalışma zamanı her kurucuya `NEW`'un ilk argümanlarını da verirdi); `SUPER(değer)` AST'de «object is not callable», MIR'de çalışma anı hatası, native x64'te derleme hatası, JS'te yürütme anı hatası verirdi, WASM ve eski AST-x64 **hata vermeden yok sayardı** (✖ SESSİZ, G-NESNE-27); parametreli tabanda altı yol beş ayrı davranırdı (✖ FARK, G-NESNE-25); fazla `NEW` argümanını yalnız AST reddeder, MIR ve native x64 sessizce atardı (✖ FARK, G-NESNE-62). Hepsi **kaynakta düzeltildi** (2026-10-17: S-485, S-487, S-483, S-619). Kitap yeni ikiliyle yeniden ölçülene kadar bu tablo ölçüm ikilisini gösterir.

## 11.5 Arayüz

`INTERFACE`, bir sınıfın uyması gereken metot imzalarını tanımlar. `CLASS X IMPLEMENTS IA, IB` ile bir sınıf **birden çok arayüz** uygulayabilir. Metotlardan biri eksikse
derleme hatası alırsınız (`interface method missing implementation CM.A for IA`). Arayüz tipli değişken yalnız o arayüzün metotlarını görür.

{{ORNEK:07_yapi/interface|baslik=INTERFACE ve IMPLEMENTS}}

{{ORNEK:49_kv_nesne/arayuz_coklu|baslik=İki arayüz, iki arayüz tipli değişken}}

## 11.6 Özellik: `PROPERTY`

Alan gibi okunup yazılan, arkada metot gibi çalışan üyedir. Kısa biçim `PROPERTY Ad AS tip GET SET` yanında aşağıdaki GET/SET blok biçimi de geliştirme adayı9 ile doğrulandı. SET gövdesinde `VALUE`, özelliğin ilanlı tipinde örtük parametredir; GET veya modül kapsamında kendiliğinden tanımlanmaz.

{{ORNEK:07_yapi/property|baslik=PROPERTY GET SET}}

| Konu | Durum |
|---|---|
| `PROPERTY Ad AS tip GET` (yalnız okunur) | ✔ Yazmak altı yolda açık hatadır: `property SET accessor denied` (AST çalışma anında, MIR ailesi MIR indirgemesinde; G-NESNE-3 kapandı, S-299, `k1022zk`) |
| `PROPERTY ... GET ... END GET ... SET ... END SET` | Aday9: F32/F64 normal atama, okuma ve prefix/postfix artırım AST/MIR/iki native motorda; GET/SET sayaçları birer kez. F64 property artırımının JS/WASM yürütmesi de doğrulandı (S-638, S-640–S-644) |
| Adlandırılmış `SET(v)` parametresi | ✖ ◇ HEDEF: ayrıştırıcı desteği hâlâ açık, G-HEDEF-3 bütünüyle kapatılmadı |
| `PRIVATE` bölümünde `PROPERTY ad AS T` ve metotlarda çıplak adla kullanım | ✖ SESSİZ (G-NESNE-18): `deger = deger + d` sonrası okuma AST `42`, MIR `0`, x64 `1`, JS `undefined`. Sınıf içi durum için düz `DIM` alanı kullanın |

Geliştirme adayında gerçek yürütülen blok örneği:

```basic
CLASS Olcu
    PUBLIC
    backing AS F64
    PROPERTY Amount AS F64
        GET
            RETURN THIS.backing
        END GET
        SET
            THIS.backing = VALUE + VALUE
        END SET
END CLASS
DIM item AS Olcu = NEW Olcu()
item.Amount = 0.5
PRINT item.Amount
```

Beklenen çıktı `1`'dir. Gerçek test kaynağı
`tests/task_provider_completion/lvalue_sync/property_value_arithmetic.uxb`
ayrıca getter aritmetiğini, `property_value_shadow.uxb` ise STRING tipindeki
aynı adlı `value` alanı ile F64 VALUE parametresinin ayrımını sınar. Bu örnek
üreticinin 197 önbellek örneğine eklenmiş bir çalıştırma iddiası değildir;
yeni kayıtlı çekirdek ve ham kanıt `reports/s030_lvalue_20261021` altındadır.

### 22 Ekim — PROPERTY ve sınıf dizisi sayısal atama kanıtı

Assign6 adayı F64 PROPERTY normal/bileşik atamasında AST/MIR/iki native
motor ve JS/WASM gerçek çıktısını aynı verir: normal SET'te GET0/SET1,
bileşik += işleminde GET1/SET1. Tek/çok boyutlu CLASS dizisi sayısal alanı
atama yolunda indeks yan etkisi bir kezdir. S-650 için mixed INCDEC/call RHS sırası da dört motorda doğrudur.
Yeni çekirdeğin alias/NULL/
DELETE korumaları runtime'da ölçülür. Bu, CLASS'ın görevler arasında
paylaşım ömrü S-146 adım5 kabulü değildir; o kapı korunur. PROPERTY SET(v)
adlandırılmış parametre hedefi de hâlâ açıktır. Kanıt
reports/s030_assign_20261022/SONUC.md; bu geliştirme adayı ana sürüm değildir.

## 11.7 Sihirli metotlar: `MAGIC`

`MAGIC ADI(...) ... END MAGIC` biçimindedir (`END METHOD` ile **kapanmaz**). Sınıfın işleçlerle ve yerleşik işlevlerle nasıl davranacağını belirler:

| `MAGIC` | Ne zaman çağrılır? | Durum |
|---|---|---|
| `ADD(o)`, `SUB(o)`, `MUL(o)` | `a + b`, `a - b`, `a * b` | ✔ dört motorda |
| `DIV(o)`, `IDIV(o)`, `MOD(o)` | `a / b`, `a \ b`, `a MOD b` | ✔ dört motorda |
| `SHL(o)`, `SHR(o)` | `a SHL b`, `a SHR b` | ✔ dört motorda |
| `EQ(o)`, `NE(o)`, `LT(o)`, `LE(o)`, `GT(o)`, `GE(o)` | `=`, `<>`, `<`, `<=`, `>`, `>=` (tamsayı döndürür: doğru -1, yanlış 0) | ✔ dört motorda; sonuç `IF` koşulunda doğrudan kullanılır |
| `TOSTRING()` | `STR(nesne)` | ✔ Metin gösterimi. ✔ **AST gerilemesi kaynakta kapandı (G-NESNE-29, S-523; `k1022i` ve sonrası):** `20261013` 12:37 ile `20261014_0253` arasında, bu sihirli metot tanımlı bir sınıfta parametreli kurucuyla `NEW` yapıldıktan sonra açılan sayısal değişkenlerin çıplak yazdırılması AST'de `0` verirdi (`b = f.GetB()` sonra `PRINT b` → `0`; `PRINT f.GetB()` doğruydu). Neden metodun sonucu değil, kurucu çerçevesinden kalan sınıf bilgisiydi (AST yeniden kullanılan değişken yuvasında sınıfı sıfırlamıyordu); MIR, x64 ve JS her zaman doğruydu |
| `AND(o)`, `OR(o)`, `XOR(o)` | `a AND b` … | ◐ 20261007 derlemesinde AST ve MIR ✔, x64 ve JS **derlemede reddeder** (`ADIM25 … BINARY: FAIL_EXPECTED_OPCODE_NOT_FOUND`); 20261013 sonrası derlemelerde dört motorda ✔ (S-443). Kanca gövdesinde alana bit sonucu atarken ifadeyi parantezleyin: `r.v = (v AND o.v)` (G-ISLEC-7: parantezsiz yazım `0` verir) |
| `CALL(x)` | `a(3)` | ✖ (G-NESNE-21): yalnız `PRINT a(3)` içinde ve yalnız AST'de |
| `GET(ad)`, `SET(ad, x)` | olmayan alanı okuma / yazma | ✖ (G-NESNE-21): `GET` yalnız AST'de çalışır (MIR `0`, JS `undefined`, x64 derlemez); `SET` her motorda reddedilir |

{{ORNEK:22_kurallar/operator_magic_add|baslik=MAGIC ADD}}

{{ORNEK:49_kv_nesne/vektor_magic|baslik=Orta düzey: vektör sınıfı + - * ve TOSTRING}}

{{ORNEK:49_kv_nesne/magic_islec_kumesi|baslik=Bölme, kalan, kaydırma ve karşılaştırma kancaları}}

> **✔ Kapandı (G-NESNE-4, S-233; kaynakta, `k1022n` ve sonrası):** Sınıfta `MAGIC TOSTRING` varsa nesneyi doğrudan `PRINT n` ile yazdırmak `PRINT STR(n)` ile aynı sonucu verir (`PRINT n`, `PRINT "n="; n`; AST, MIR, native x64, eski AST-x64 ve JS `K7`); `MAGIC TOSTRING`'i olmayan sınıfın örneğini yazdırmak altı yolda aynı derleme hatasıdır (`UXB_PRINT_OBJECT`). `20261014_0253`'te AST `0`, MIR `OBJECT#0`, native ve eski AST-x64 adres, JS `[object Object]` yazardı. Yine de niyeti açık yazmak için `PRINT STR(n)` tercih edilir.

`OPERATOR +(...) ... END OPERATOR` biçimi (eski tasarım kılavuzundaki) **ayrıştırılır ama işleci bağlamaz** (G-NESNE-15): `c = a + b` ikisi sınıf tipliyken `+` sonucu `I32` sayılır ve "assignment cannot convert TYPE_I32 to …" ile reddedilir. İşleç için `MAGIC ADD` yazın.

> **Tanınmayan `MAGIC` adı hata vermez (G-NESNE-14, ✖ SESSİZ):** `MAGIC BU_YOK() … END MAGIC` ve henüz hiçbir şeye bağlı olmayan `MAGIC ITER()` kabul edilir, işe yaramaz. Yazım hatasını derleyici yakalamaz; adları yukarıdaki listeyle karşılaştırın.

## 11.8 Orta düzey örnek: banka hesabı

Alan `PRIVATE` tutulur, değişiklik metotlarla yapılır, kural ihlali `THROW` ile bildirilir, çağıran `TRY/CATCH` ile yakalar:

{{ORNEK:49_kv_nesne/banka_hesabi|baslik=Kapsülleme + hata yönetimi}}

## 11.9 Benzerlerinden farkı

| İkili | Fark |
|---|---|
| `TYPE` ve `CLASS` | `TYPE` değer tipi (atama kopyalar), davranışı yok; `CLASS` referans tipi, metotları var |
| `EXTENDS` ve `IMPLEMENTS` | Başka sınıftan **gerçek kod** devralma / arayüzün **sözleşmesine** uyma |
| `VIRTUAL` ve `OVERRIDE` | Metodu değiştirilebilir ilan etme / alt sınıfta değiştirme |
| `THIS` ve `ME` | İkisi de geçerli nesnedir; ayrı çağırırlar: `THIS.m()` yazıldığı sınıfın uygulamasını **doğrudan**, `ME.m()` (ve niteliksiz `m()`) gerçek nesne türüne göre **sanal** çağırır (11.10; **kaynakta düzeltildi**, G-NESNE-24: ölçüm ikilisinde AST ikisini de doğrudan, öbür motorlar ikisini de sanal çağırırdı) |
| `SUPER` ve `BASE` | `SUPER` çalışır; `BASE` yoktur |
| `MAGIC` ve `METHOD` | `MAGIC` dilin tanıdığı özel davranışları bağlar (işleç, `STR`); `METHOD` sıradan metottur |
| `NEW`/`DELETE` ve kapsam çıkışı | Nesne yaşamı **elle** yönetilir; kapsam bitince yıkıcı çalışmaz. Yeniden atama (`a = NEW …`) eski nesneyi yıkmaz (altı yolda aynı); yıkmak için `DELETE` yazılır, nesneyi ölü işaretler (11.2) |

## 11.10 Tasarlanan OOP sözleşmesi (◇ HEDEF)

`docs/OOP_HEDEF_TASARIM_VE_UYGULAMA_PLANI_20260915_TR.md` (2026-09-15), nesne yönelimli yüzeyi tek bir sözleşme altında toplayan bir **tasarım önerisidir** ("v1"). Belge, uygulandığı ya da motorların geçtiği iddiası olmadığını yazar; `DELETE`/başvuru sayımı modeli, `MIXIN`'in trait'e geçişi ve `VALUE` profili gibi başlıkları da **ürün onayına** bırakır (`THIS`'in doğrudan anlamı da böyleydi; Mete'nin 2026-10-16 tasarım belgesi `THIS` doğrudan, `ME` sanal diye açıkça yazdığından karar verilmiş ve uygulanmıştır: aşağıda). Aşağıdakiler bu yüzden kesin karar değil ◇ HEDEF'tir (G-HEDEF-4, G-HEDEF-25); "Bugün" sütunları bu kılavuzun hazırlığında ölçülenleri gösterir.

### `THIS`, `ME` ve `SUPER`: görev ayrımı

| Biçim | Tasarlanan anlam | Metot çağrısı |
|---|---|---|
| `THIS` | Bu metodun gövdesini yazan sınıfın uygulama görünümü | **Doğrudan**; sanal yuvayı yeniden dağıtmaz |
| `ME` | Aynı nesnenin çok biçimli davranışı | Sanal ya da arayüz yuvası varsa **gerçek nesne türüne göre**; sıradan metotta doğrudan |
| `SUPER` | Bu gövdenin sahibinin **doğrudan** tabanından başlayan uygulama | Doğrudan taban uygulaması; türetilmiş geçersiz kılmaya dönmez |

Üçü de aynı nesnenin kimliğini taşır; fark üye çözümlemesinde ve çağrı seçimindedir. Gövdedeki niteliksiz **alan** kullanımı `THIS.alan` ile eşdeğerdir; niteliksiz **metot çağrısı** `ME.metot()` (sanal) ile eşdeğerdir, doğrudan çağrı `THIS.metot()` ile açık yazılır. Planın ayırt edici örneği:

```basic
CLASS Base
    PUBLIC
    VIRTUAL METHOD Value() AS I32
        RETURN 10
    END METHOD
    METHOD Inspect() AS I32
        RETURN THIS.Value() * 100 + ME.Value()
    END METHOD
END CLASS
CLASS Child EXTENDS Base
    PUBLIC
    OVERRIDE METHOD Value() AS I32
        RETURN SUPER.Value() + 10
    END METHOD
END CLASS
DIM c AS Child = NEW Child()
PRINT c.Inspect()
```

Sonuç **`1020`** olur: `THIS.Value()` taban uygulamasını (10), `ME.Value()` türetilmiş uygulamayı (20) çağırır. **Kaynakta düzeltildi (2026-10-17, G-NESNE-24, G-NESNE-46):** altı yolda `1020`. Ölçüm ikilisinde (`20261014_0253`) hiçbir motor ayrımı uygulamıyordu: AST `1010`, MIR, x64, JS, WASM ve eski AST-x64 `2020` yazıyordu. Ek kurallar (◇ HEDEF): `ME` dinamik üye araması değildir, yani taban sınıf kodu yalnız türetilmiş sınıftaki bir alana `ME` ile erişemez (bugün de reddedilir, ama iletisi yanıltıcıdır: `explicit cast TYPE_OBJECT to …`); `THIS` ve `ME` yeniden atanamaz (`THIS = NEW K()` bugün de reddedilir, ama iletisi yine yanıltıcıdır: `assignment requires explicit cast K to TYPE_OBJECT`); `SUPER` tek başına değer değildir (`x = SUPER` bugün aynı yanıltıcı iletiyle reddedilir); `STATIC` üyede üçü de yasaktır (bugün de `THIS/ME cannot be used in a STATIC class member` ile reddedilir); `THIS`/`ME` erişim denetimini aşmaz; kurucu ve yıkıcı içinden sanal çağrı yasaktır (**kaynakta uygulandı**, G-NESNE-40: `ME.m()` ve niteliksiz `m()` **sanal** `m` için derleme hatasıdır, `THIS.m()` ve sanal olmayan çağrı serbesttir). Eski `THIS.sanalMetot()` kodunun davranışı değişti (artık doğrudan çağırır): depodaki 565 programın (413'ü sınıflı ya da arayüzlü) anlamsal denetimi eski ve yeni derleyicide karşılaştırıldı ve yeni kurallarla reddedilen hiçbir mevcut program çıkmadı; kendi kodunuzda dinamik davranış istediğiniz yerde `ME.sanalMetot()` yazın.

### Türler, kimlik ve kopyalama

| Yapı | Tasarlanan sözleşme | Bugün |
|---|---|---|
| `TYPE` | Yönetilen değer kaydı; atama alan alan kopyalar; içindeki `CLASS` alanları başvuru olarak kopyalanır | Atama değer kopyasıdır (dört motor); `CLASS` alanı sınırları: G-NESNE-10 |
| `STRUCT … ABI C` | C yerleşimli kayıt; ham blok kopyası yalnız basit kopyalanabilir türlerde | Bölüm 10 |
| `UNION … ABI C` | Ortak bayt depolama; yönetilen başvuru reddedilir | Bölüm 10 (G-VERI-11) |
| `ENUM` | Adlandırılmış sabit kümesi; tamsayı taban türü; aralık doğrulaması; açık sayısal dönüşüm | Bölüm 10 |
| `CLASS` | Kimlikli başvuru nesnesi; atama başvuruyu paylaşır, kopyalamaz | Dört motorda ✔ |
| `INTERFACE` | Ayrı nesne oluşturmayan, kimlik + arayüz dağıtım görünümü | AST, MIR, x64 ✔; JS'te `nan` (G-JS-3; asıl neden argümanın düşmesi, G-JS-15, kaynakta düzeltildi); `IMPLEMENTS`'siz sınıf: G-NESNE-41; eski AST-x64'te arayüz tipli parametre: G-NESNE-42 |

* Varsayılan eşitlik **kimlik eşitliğidir** (`a = b`, iki değişken aynı nesneyi gösteriyorsa `-1`; bugün dört motorda ✔). Değer eşitliği kullanıcı sözleşmesiyle gelir; `EQ` ve `HASH` birlikte tutarlı olmalı, eşit nesneler aynı özeti vermelidir.
* Kopyalama: `CloneShallow` ile `CloneDeep` ayrımı açık yazılır; derin kopya döngüleri ve ortak başvuruları koruyan bir ziyaret tablosu ister; yerel kaynaklar varsayılan olarak kopyalanamaz. Bugün ikisi de yoktur.
* `NULL` ile sarkan başvuru ayrılır; tür sınama ve **denetimli dönüştürme** (checked cast) tek sözleşmedir; başarısız daraltma sessiz sıfır ya da yanlış işaretçi üretmez. Bugün `INSTANCEOF` yalnız AST'dedir (11.4).

### Kalıtım, erişim ve metot

* 15 Eylül önerisi: bir sınıfın **tek uygulama tabanı** ve **çok arayüzü** vardır; çoklu durum kalıtımı yoktur (bugün de böyledir). **Bu madde 2026-10-15'te Mete'nin kararıyla değişti:** uXBasic nesne yönelimli paradigmayla doğduğu için OOP, çoklu kalıtım ve karışım dahil çok güçlü olmalıdır (G-NESNE-30, karar bekliyor; seçenekler 11.12'de).
* `OVERRIDE` yalnız var olan sanal yuvayla, aynı parametre / `BYREF` yönü ve dönüşle eşleşir (ilk sürümde dönüş tipi birebir; kovaryans sonradan). Bugün imza uyuşmazlığı ayrıştırmada reddedilir (`METHOD: OVERRIDE signature …`).
* `FINAL` sınıf türetilemez, `FINAL` metot geçersiz kılınamaz; `SEALED`, `FINAL CLASS`'ın belgelenmiş eşanlamlısıdır; `ABSTRACT` sınıf doğrudan oluşturulamaz ve soyut ya da arayüz yuvaları tamamlanmadan somut sınıf olmaz. **Ölçüm ikilisinde ayrıştırılamaz** (G-NESNE-6): anlamsal ve çalışma anı denetimleri vardı (soyut sınıfa `NEW` reddi, `FINAL`/`SEALED` sınıfı türetme reddi) ama `ABSTRACT CLASS` yazımına kaynaktan ulaşılamıyordu; kök neden bulundu ve kaynakta düzeltildi (G-NESNE-38).
* `PUBLIC` herkese, `PRIVATE` yalnız bildiren sınıfa, `PROTECTED` bildiren sınıfa ve türevlerine açıktır; `PROTECTED` için alıcı kuralı da denetlenir (türetilmiş sınıf rastgele bir taban örneğinin korumalı durumuna erişemez). `RESTRICTED` paket ya da modül içi erişimdir (ham klasör yoluna bağlı değildir); `FRIEND` yalnız açıkça adı geçen sembollere sınırlı yetki verir. Bugün alanlarda erişim denetimi yoktur (G-NESNE-2) ve `RESTRICTED` yalnız AST'de zorlanır (G-NESNE-19).
* Alan adını kalıtımla gizlemek **varsayılan hatadır** (bugün sessiz: G-NESNE-28). Aşırı yükleme ile geçersiz kılma farklı şeylerdir; aşırı yükleme derleme zamanında çözülür, eşit iyi aday belirsizlik hatasıdır ve dönüş tipi tek başına aşırı yüklemeyi ayıramaz. Bugün aynı adlı iki metot `duplicate member` ile reddedilir.
* **Genel (jenerik) sınıf ve arayüzler** hedeftedir: açık tür parametreleri, kısıt denetimi, varsayılan değişmezlik (invariance); ilk uygulama somutlaştırmadır (monomorphization). Bugün yoktur (G-HEDEF-4).

### Özellik, sihirli metot ve işleç

* `PROPERTY` saklama alanı değil, `GET`/`SET` erişimci sözleşmesidir. Yalnız `GET` olan özellik dışarıdan okunur, yalnız `SET` olan okunamaz; indeksli özellikte iki erişimcinin indeksleri aynı tiptedir. Sanal özelliğin `GET` ve `SET` yuvaları ayrı ama aynı özellik kimliği altındadır. Yalnız-`GET` özelliğe yazmak altı yolda açık hatadır (`property SET accessor denied`, G-NESNE-3).
* `READONLY` alan kurulum sonunda sabitlenir ama başvurunun hedefini dondurmaz; `IMMUTABLE` nesne grafiği için daha güçlü bir güvencedir; `MUTABLE` bu güvenceyi sessizce delmez.
* `OPERATOR` ile ona karşılık gelen bilinen `MAGIC` aynı davranış yuvasına normalleşir; ikisini aynı sınıfta çelişkili tanımlamak hatadır. `MAGIC GET/SET/CALL` yalnız normal üye çözümlemesinde üye **bulunamayınca** devreye girer; `PRIVATE` ihlalini ya da yanlış imzayı gizleyemez. `TOSTRING` açık dönüşüm ve yazdırma sözleşmesine bağlıdır (biçim, hata, özyineleme koruması). `ANDALSO`/`ORELSE` kısa devresi korunur.
* `a().P += f()` sırası: alıcı bir kez, `GET` bir kez, sağ taraf bir kez, işleç bir kez, `SET` bir kez; ara adım hata verirse sonrakiler çalışmaz.

### Karışım (trait), dekoratör ve nesne ömrü

* `MIXIN` gizlice tek tabana dönüştürülmez; **açık trait bileşimi** olur. Trait varsayılan metot gövdelerini ve gereken arayüzleri bildirir, ilk sürümde durum taşımaz. İki trait aynı imzayı verirse sonuncusu kazanmaz: açık seçim, yeniden adlandırma ya da sınıfta geçersiz kılma gerekir. Trait içinde `SUPER` yasaktır. `USES` ise nesne bileşimidir (içerilen parça + açık delegasyon) ve `MIXIN` ile eşanlamlı değildir.
* `DECORATOR`'ın her biri için kimlik/sürüm, tür, geçerli hedef, argüman tipleri, tekrarlanabilirlik ve sıra kayıtlıdır. Üç türü vardır: **metadata** (türlenmiş öznitelik kaydı), **derleme dönüşümü** (normal AST üyeleri üretir), **çağrı sarmalama** (tek genel giriş + özgün gövde çağrısı). Bilinmeyen dekoratör hatadır; metadata kendi başına iş yapmaz; `D`, `E` sırasıyla bildirilirse `D(E(gövde))` olur (giriş `D`, `E`; çıkış `E`, `D`; temizlik `FINALLY` güvencesiyle).
* **Nesne ömrü:** yönetilen `CLASS` için güçlü başvuru sayımı + **zayıf (weak) başvuru**; güçlü döngüler otomatik toplanmış sayılmaz, zayıf bağlantı ya da açık döngü kırma gerekir. `NEW` önce taban alanlarını, sonra türetilmiş alanları hazırlar; taban kurucu önce çalışır; parametreli tabanda `SUPER(...)` zorunludur. Kurucu hata verirse yalnız kurulmuş parçalar ters sırayla temizlenir ve nesne yayımlanmaz. Son güçlü başvuru bırakılınca yıkıcı **türetilmişten tabana, bir kez** çalışır; yıkıcıdan istisna dışarı kaçmaz. `DELETE` hedef değişkendeki güçlü başvuruyu bırakıp `NULL` yapar, öbür takma adları geçersizleştirmez; `Close`/`Dispose` kaynağı erken kapatır ve tekrar çağrılabilir. Nesne durumları: `allocated`, `constructing`, `live`, `disposing`, `disposed`.
* Bugün: başvuru sayımı ve zayıf başvuru yoktur (yaşam **elle** yönetilir, 11.2); **Kaynakta uygulandı (2026-10-17):** taban kurucusu zinciri `SUPER(...)` ile kurucu gövdesindedir, `NEW` yalnız kendi sınıfının kurucusunu çağırır (11.4; G-NESNE-25, G-NESNE-27); **Kaynakta uygulandı (2026-10-17, G-HEDEF-31, S-574):** `DELETE` yıkıcıyı nesnenin gerçek sınıfından türetilmişten tabana **bir kez** çalıştırır, değişkeni `NOTHING` yapar ve nesneyi **ölü** işaretler; öbür takma adlar da ölü nesneye erişince hata alır. Bu, yukarıdaki 15 Eylül önerisinden bilerek ayrılır (orada `DELETE` yalnız kendi başvurusunu bırakır ve öbür takma adları geçersizleştirmez); başvuru sayımı olmadığı için o model sarkan başvuruyu sessiz bırakırdı. Mete'nin tasarım konuşması (`UXB OPP SISTEMI TASARIM VE TARTISMALARI.md`) `DELETE`'in yıkıcıyı çalıştırıp değişkeni `NOTHING` yaptığını, otomatik yıkım olmadığını söyler; takma adların ölü işaretlenmesi ise **varsayılan olarak uygulanan** bir karardır ve onayınıza sunulur (Bölüm 23). Bellek `DELETE`'te geri verilmez; zayıf başvuru ve belleğin geri kazanımı ◇ HEDEF'tir.

### `UXClazz` profilleri ve kütüphane sınırı

| Profil | Hedefte gerçek garanti | Sınır |
|---|---|---|
| `DATA` | Kurucu, denetimli erişimciler, açık `DERIVE` üretimi | Normal `CLASS` çıktısı |
| `VALUE` | Değer eşitliği, kopyalama, değişmezlik | Sıradan `CLASS` üretmekle "değer depolaması" sağlanmaz; ayrı değer indirgemesi gerekir |
| `ENTITY` | Sabit kimlik, sürüm, kimlik temelli eşitlik | Veritabanı kaydı otomatik değildir |
| `COMPONENT` | İçerilme, sahiplik, bağlama / ayırma ömrü | Bileşen-varlık zamanlayıcısı otomatik değildir |
| `ACTOR` | Posta kutusu, sıralı işlem, ileti tipleri, kapanış | Gerçek aktör çalışma zamanı gelmeden "destekleniyor" sayılmaz |
| `NATIVE` | Dış kaynağa tipli tutamaç, ABI ve sahiplik sözleşmesi | C++ nesne adresi BASIC sınıf adresi değildir |

Bugün bu profiller derleyicide yoktur; üretici `tools/uxclazz/uxclazz.py` dış araçtır (G-HEDEF-2, Bölüm 16.9). Tasarım ayrıca şunları ister: `uxclz` köprüsünde `TypeId`, `ObjectId`, `InterfaceId` ve `MethodId` ayrı alanlardır; iki çalışma zamanının başvuru sayımı açık bir bağdaştırıcıyla bağlanır; ödünç alınan sonuç sahibinden uzun yaşayamaz; FFI'da nesne ya da metot istisnası C sınırından taşmaz (durum kodu + türlenmiş hata sonucu); web hedefinde DLL yüklenmiş varsayılmaz.

### Anahtar sözcük politikası ve uygulama sırası

`THIS`/`ME`/`SUPER` örnek bağlamında özel alıcı sözcüklerdir ve aynı bağlamda kullanıcı değişkeni olamaz. `VIRTUAL` bellek deyimi ile `VIRTUAL METHOD`, `GET` dosya deyimi ile özellik/`MAGIC`, `SET` koleksiyon tipi ile özellik/`MAGIC` açık ayrıştırıcı bağlamlarıyla ayrılır. Dekoratör, profil ve `DERIVE` adları gereksiz yere ayrılmış sözcük yapılmaz. Plan, uygulamayı şu paketlerle önerir: P0 dil sözleşmesi ve motor matrisi → P1 adlar ve bağlamsal anahtar sözcükler → P2 alıcı biçimleri (`THIS`/`ME`/`SUPER`, `1020` örneği) → P3 yöntem/yuva kimliği ve ortak çözümlenmiş plan → P4 nesne ömrü, takma ad, zayıf başvuru, kurucu hatası → P5 bütün motorlarda çekirdek OOP eşliği → P6 özellik/işleç/aşırı yükleme → P7 trait ve dekoratör hattı → P8 `UXClazz`/`uxclz`/FFI sahipliği → P9 jenerikler, `VALUE`, yansıma, aktör/bileşen → P10 geçiş aracı, belge, editör, yayın kapısı. Kabul ölçütü: her test yalnız çıktıyı değil dönüş/istisna, yan etki sırası, yıkıcı sayısı ve sahiplik dengesini de doğrular; **iki motor aynı yanlış sonucu verince geçmiş sayılmaz**; desteklenmeyen yetenek görünür biçimde `UNSUPPORTED` olarak kalır ve hedef kapsamındaysa paketin kapanmasını engeller.

## 11.11 Nesne yönelimli programlamayla ilgili programlama kararları

* **Taban kurucusu parametre istiyorsa türetilmiş kurucunun ilk satırına `SUPER(...)` yazın** (G-NESNE-25, G-NESNE-27; **kaynakta düzeltildi**): yazmazsanız derleyici `UXB_BASE_CTOR_REQUIRED` der. `NEW`'a kurucunun parametre sayısı kadar argüman verin (G-NESNE-62). **Ölçüm ikilisinde** parametreli taban kurucusuna güvenmeyin: altı yol beş ayrı davranır ve `SUPER(...)` yoktur; ortak başlatmayı bir `Baslat()` metoduna koyup `NEW`'dan sonra açıkça çağırın, parametreli kurucusu olan bir sınıftan türetmeyin.
* **Şablon-metot için (taban metodunun türetilmiş geçersiz kılmayı çağırması) `ME.m()` ya da niteliksiz `m()` yazın**; `THIS.m()` her zaman yazıldığı sınıfın uygulamasını çağırır (G-NESNE-24, altı yolda aynı; ölçüm ikilisinde AST'de ikisi de doğrudandı). Kurucuda ve yıkıcıda sanal metodu `ME`/niteliksiz çağırmak derleme hatasıdır; ortak işi sanal olmayan bir metoda koyun ya da `THIS.m()` yazın (G-NESNE-40); taban ve türetilmiş sınıfta aynı alan adını yinelemek artık derleme hatasıdır.
* `DELETE` ettiğiniz nesneyi **başka bir değişkende saklamayın**: silindikten sonra o ad ölü nesneyi gösterir ve kullanılınca hata verir (11.2). Taban tipli değişkenle silmek türetilmiş yıkıcıyı da çalıştırır (**kaynakta düzeltildi**, G-NESNE-26); ölçüm ikilisinde AST dışında beş yol türetilmiş yıkıcıyı atlar, o ikilide nesneyi yarattığınız sınıfın tipiyle tutup silin.

* **Veri ile davranış birlikteyse `CLASS`, yalnız veriyse `TYPE`** yazın. `TYPE` değer tipidir (atama kopyalar), `CLASS` referans tipidir (atama aynı nesneye ikinci ad verir).
* Nesneyi `DIM d AS Sinif = NEW Sinif(...)` ile üretin ve **değişken adını sınıf adından farklı** seçin (`CLASS Kutu` varken `DIM kutu1 AS Kutu`); aynı ad `variable K conflicts with CLASS K` hatası verir.
* **Her `NEW` için bir `DELETE` yazın.** Yıkıcı kapsam bitince çalışmaz, yalnız `DELETE` ile çalışır; dosya, bellek ya da tutamaç tutan sınıflarda temizliği unutmayın. Başka bir nesneye sahip olan sınıf, onu kendi yıkıcısında `DELETE` eder (`DELETE cocuk`; **kaynakta**, G-NESNE-59). Boş ya da zaten silinmiş bir değişkene `DELETE` yazmak zararsızdır.
* Nesneyi kopyalamak için `b = a` yazmayın: aynı nesneye ikinci ad verir. Kopya gerekiyorsa **yeni nesne üretip alanları tek tek kopyalayın**.
* Alanları metotlarla yönetin, kuralları `THROW`/`ASSERT` ile koruyun; **`PRIVATE` alan erişimi dışarıdan denetlenmez** (G-NESNE-2), yani dilin sizi korumasına güvenmeyin.
* Çok biçimlilik için `VIRTUAL` + `OVERRIDE` kullanın; üst sınıf metodunu `SUPER.Ad()` ile çağırın (`BASE` yoktur). Ara sınıfın `OVERRIDE`'ını alt-alt sınıfta **yeniden yazın** (G-NESNE-7).
* Soyutluk gerektiğinde `INTERFACE` kullanın (`ABSTRACT`, `FINAL`, `SEALED` ölçüm ikilisinde ayrıştırılamaz; iki `MIXIN` ve `EXTENDS`'li `MIXIN` reddedilir: G-NESNE-6, G-NESNE-38). İşlev parametresini arayüz tipinde alırsanız bağımlılık tek yerde kalır; bir sınıf birden çok arayüz uygulayabilir; ama arayüz tipli parametreye `IMPLEMENTS` yazmamış sınıf verirseniz altı yol ayrışır (G-NESNE-41).
* Nesneyi yazdırırken `PRINT STR(n)` yazın ve sınıfa `MAGIC TOSTRING()` ekleyin; `PRINT n` de artık aynı sonucu verir, `MAGIC TOSTRING`'i olmayan sınıfta ise derleme hatasıdır (G-NESNE-4, S-233 kapandı); `20261014_0253` ikilisinin AST'sinde `MAGIC TOSTRING` tanımlı sınıfın sayısal dönüşlü metodunun sonucunu değişkene yazmak `0` verirdi (G-NESNE-29; kaynakta kapandı, S-523). İşleç sonucunu hemen kullanın; ardışık saklama ya da `a = a * b` zinciri AST'de yanlış olabilir (G-NESNE-9).
* x64'e derleyecekseniz **bir ifadede iki ondalıklı alanı birlikte okumayın** (`k * k`, `k + k`: sonuç `0`/çöp çıkar, G-NESNE-43; alanı önce yerel değişkene kopyalayın) ve ondalıklı alana tamsayı sabiti yazmayın (`3.0` yazın): sonuç çöp çıkar (G-NESNE-8). Eski AST-x64'te `F64` parametreli **kurucu** alana çöp yazar (G-NESNE-44; kaynakta düzeltildi, `NEW` argümanı tamsayı yazmacında gidiyordu). Nesne dizisi (`DIM d(n) AS Sinif`) yalnız MIR'de doğru çalışır: x64 ve eski AST-x64 derlemez, AST yanlış sonuç verir (G-NESNE-61); nesneleri ayrı değişkenlerde tutun.
* `RETURN THIS` ile yöntem zinciri kurmayın (G-NESNE-5); `STATIC` **alana** güvenmeyin, motorlar farklı davranır (G-NESNE-1); `STATIC` **metot** ise altı yolda aynı çalışır (11.2).
* Yazılabilir özellik için `PROPERTY Ad AS tip GET SET` (ya da gövdeli `GET`/`SET`) yazın; yalnız okunur (`GET`) özelliğe yazmak altı yolda açık hatadır (G-NESNE-3 kapandı).

## 11.12 OOP'de neler eksik? (2026-10-15 denetimi)

Mete (2026-10-15): uXBasic nesne yönelimli programlama paradigmasıyla doğdu; OOP sistemi çok güçlü ve farklı kullanımlara açık olmalı. Aşağıdaki tablo, 15 Eylül tasarımına (11.10) ve altı yolda ölçüme (`20261014_0253`) göre yetenek yetenek durumu gösterir.

| Yetenek | Durum | Kayıt |
|---|---|---|
| Tek tabanlı kalıtım, `VIRTUAL`/`OVERRIDE`, `SUPER.Ad()` | ✔ (sınırlar 11.4'te) | G-NESNE-7, G-NESNE-24, G-NESNE-25 |
| Çok arayüz (`IMPLEMENTS IA, IB`) | ✔ AST, MIR, x64; JS ≠, WASM ≠ | G-JS-3 |
| **Çoklu kalıtım** (`EXTENDS A, B`) | ✖ ayrıştırma hatası; **karar: B (2026-10-16)**, çakışma anahtar sözcükleriyle denetlenir (11.13) | G-NESNE-30, G-HEDEF-40 |
| **Karışım / trait** (`MIXIN`) | ◐ gövdede tek `MIXIN Sinif` ✔ (altı yol); iki karışım, `EXTENDS`'li karışım, blok biçimi ✖; tasarımda açık trait bileşimi ◇ HEDEF | G-NESNE-6, G-HEDEF-4, G-HEDEF-39 |
| `USES` bileşimi, jenerik sınıf, `DECORATOR` | ✖ ◇ HEDEF | G-HEDEF-4, G-HEDEF-25 |
| `ABSTRACT`, `FINAL`, `SEALED` | ✖ ölçüm ikilisinde ayrıştırılamaz; kaynakta düzeltildi (anlamsal denetimler zaten vardı) | G-NESNE-6, G-NESNE-38 |
| Arayüz mirası (`INTERFACE IB EXTENDS IA`) | ✖ ayrıştırma hatası | G-NESNE-31 |
| Arayüzde gövdeli (varsayılan) metot | ✖ ayrıştırma hatası | G-NESNE-34 |
| Taban kurucu zinciri, `SUPER(...)` | ✔ **kaynakta uygulandı (2026-10-17):** altı yolda aynı; ölçüm ikilisinde parametresiz zincir ✔, parametreli taban kurucusu beş ayrı davranış, `SUPER(...)` yok (WASM ve eski AST-x64 sessizce `0` yazar) | G-NESNE-25, G-NESNE-27, G-NESNE-62 |
| Kurucu aşırı yükleme (birden çok `CONSTRUCTOR`) | ✖ ayrıştırma hatası | G-NESNE-35 |
| Metot aşırı yükleme | ✖ AST `duplicate routine`; MIR ve JS yanlış sonuç; x64 derlemez | G-YORDAM-1 |
| İç içe sınıf | ✖ ayrıştırma hatası | G-NESNE-32 |
| Sınıf sabiti (sınıf içinde `CONST`) | ✖ ayrıştırma hatası | G-NESNE-33 |
| `STATIC` alan | ◐ motorlara göre değişir | G-NESNE-1 |
| `STATIC` metot | ✔ altı yolda aynı (kaynakta düzeltildi) | G-NESNE-49 … G-NESNE-56 |
| Tür sınama `INSTANCEOF(nesne, Sinif)`, `IS`, `AS` | ◐ `INSTANCEOF` yalnız AST (`-1`); `s IS Kare` ve `s AS Kare` ayrıştırma hatası ◇ HEDEF | G-NESNE-36, G-HEDEF-32 |
| Boş nesne / boş başvuru (`NULL`, `NOTHING`) | ✔ **kaynakta uygulandı (2026-10-17, Mete kararı):** altı yolda çalışır; ölçüm ikilisinde yüzeyde yok | G-TIP-31, G-NESNE-58 |
| Alan erişim denetimi | ✖ metotta denetlenir, alanda denetlenmez | G-NESNE-2 |
| `PROPERTY` blok biçimi | ✖ ◇ HEDEF | G-HEDEF-3 |
| Zayıf başvuru, başvuru sayımı, kapsam çıkışında yıkıcı | ✖ ◇ HEDEF (yaşam elle yönetilir) | G-HEDEF-25 |
| `DELETE` sözleşmesi: gerçek türe göre yıkıcı, ölü işareti, nesne alanı ve arayüz tipli hedef | ✔ **kaynakta uygulandı (2026-10-17);** ölçüm ikilisinde altı yol ayrışır | G-HEDEF-31, G-NESNE-20, G-NESNE-22, G-NESNE-23, G-NESNE-26, G-NESNE-59, G-NESNE-60 |
| Sınıf tipli dizi elemanı (`DIM d(2) AS Sinif`) | ✖ yalnız MIR doğru; öbür beş yol yanlış sonuç ya da açık ret | G-NESNE-61 |
| İşleç yükleme (`MAGIC ADD` …) | ✔ AST, MIR, x64, JS; WASM ≠ | G-NESNE-9, G-NESNE-15 |
| İşlev değeri / geri çağrı (`FUNCTION_PTR`), lambda | ✖ ◇ HEDEF | G-TIP-8, G-HEDEF-26 |

### Çoklu kalıtım nedir, A, B ve C ne demek? (karar: **B**, 2026-10-16, S-555)

**Mete'nin cevabı (2026-10-15):** «önerdiğin gibi» (C) dedi, ama seçeneklerin içeriğini tam anlamadığını söyledi; sade anlatım bu yüzden eklendi. **2026-10-16'da kararını verdi: «B ile devam».** Yani sınıf birden çok tabandan hem davranışı hem alanları devralabilecek. Aynı mesajda bir fikir getirdi: iki tabandan **aynı adlı metot** gelirse çakışma çıkar; miras alan sınıf bazı anahtar sözcüklerle bu birleştirmeyi durdurabilsin. **Cevap: evet**; tasarım 11.13'te ve `docs/tasarim/UXB_S555_COKLU_KALITIM_B_VE_CAKISMA_DENETIMI_20261016_TR.md` içindedir. Aşağıdaki A/B/C anlatımı, kararın neyi seçtiğini anlamak için bırakıldı.

**Önce kısa bir anlatım.** *Kalıtım*, bir sınıfın başka bir sınıftan özellik ve davranış devralmasıdır: `Kopek` sınıfı `Hayvan` sınıfından türeyince hayvanın yaptığı her şeyi (yemek, uyumak) kendiliğinden yapar. Bugün bir sınıfın **tek bir** tabanı (ebeveyni) olabilir (`CLASS Kopek EXTENDS Hayvan`). Bir sınıf ayrıca istediği kadar **arayüz** imzalayabilir (`IMPLEMENTS`); arayüz yalnız bir sözdür ("şu işlevleri yapabilirim"), içinde hazır kod ve veri yoktur. *Çoklu kalıtım* ise bir sınıfın birden çok ebeveynden devralmasıdır; örneğin `AmfibiArac`, hem `KaraAraci` hem `SuAraci` sınıfından.

Üç seçenek, bu işin ne kadarını ve hangi sırayla yapacağımızı belirler (örneklerdeki yazım yalnız anlatım içindir; gerçek yazım uygulamada kesinleşir):

| Seçenek | Sade anlatım | Küçük örnek (◇ HEDEF; bugün çalışmaz) | Artısı | Eksisi |
|---|---|---|---|---|
| **A. Durumsuz karışım** | Sınıfın yine **tek** ebeveyni (verisini taşıyan sınıf) olur; üstüne istediği kadar "yetenek kutusu" (`MIXIN`) takılır. Kutuların içinde yalnız işlevler vardır, **veri (alan) yoktur** | `CLASS Rapor EXTENDS Belge MIXIN Yazdirilabilir, Kaydedilebilir` | Basit ve güvenli; kutularda veri olmadığı için çakışma çıkmaz; altı motora taşımak kolay | Kutu kendi verisini tutamaz (örneğin "kaç kez yazdırıldı" sayacı kutuya konamaz, sınıfın alanı olmalıdır) |
| **B. Gerçek çoklu kalıtım** | Sınıfın birden çok **gerçek** ebeveyni olur; hem işlevlerini hem **verilerini** devralır | `CLASS AmfibiArac EXTENDS KaraAraci, SuAraci` | En güçlüsü; C++ ve Python bilenlere tanıdık | **"Elmas sorunu":** iki ebeveyn de aynı büyükbabadan (`Arac`) türemişse çocuğun içinde büyükbabanın verisinden (örneğin `hiz` alanı) bir mi, iki kopya mı olur? Çocuk `hiz`i kullanınca hangisi kastedilir? Kurucular hangi sırayla çalışır? `SUPER` hangi ebeveyni çağırır? Bu soruların kuralı yazılmalı ve **altı motor aynı cevabı vermeli**; JS ve WASM'da nesnenin bellekteki dizilişi farklı olduğundan en pahalısı budur |
| **C. Aşamalı (önerim)** | **Önce A** yapılır; sonra kutular kendi verilerini de taşıyabilsin diye genişletilir (durum taşıyan karışım); **B**'ye ancak bunlar altı motorda sınanıp oturunca geçilir | A'dan B'ye yürümek | Her adım ayrı sınanır; mevcut programlar bozulmaz; B'nin zor kuralları (elmas, kurucu sırası) A'nın deneyimiyle yazılır | İki aşama sürer |

**Neden C'yi önermiştim, B seçilince ne olur?** Riskli parçayı (B) temel taşlar sağlam olduktan sonra yapmak istiyordum. Mete B'yi seçti; bu yüzden uygulama planı B'yi **aşama aşama** teslim eder (M0: tek kalıtımı altı yolda eşitle, M1: ayrık hiyerarşilerde `EXTENDS A, B`, M2: elmas, M3: karışımlar). C'nin güvenli yanı B'nin içinde kalır. Doğrudan tek adımda B, altı motoru birden riske atardı.

Hangisi seçilirse seçilsin ön koşullar aynıdır: taban kurucu zinciri (G-NESNE-25, G-NESNE-27), `ABSTRACT`/`FINAL` (G-NESNE-6), `THIS`/`ME` ayrımı (G-NESNE-24; uygulandı) ve altı motorda eşlik.

## 11.13 Yeni OOP tasarım belgeleri ve kaynak denetimi (2026-10-16)

Mete iki belge verdi ve «incele, kılavuza işle, bulduğun sorunları plan yaparak çözmeye başla» dedi: **`UXB OPP SISTEMI TASARIM VE TARTISMALARI.md`** (Mete'nin tasarım konuşması: çoklu kalıtım, `THIS`/`ME`/`SUPER[Taban]`, karışımlar, motorlara indirgeme, eksik ve deneysel özellikler) ve **`uXBasic_OOP_Tam_Sistem_Denetimi_2026-10-16.md`** (kaynak denetimi: bulgular K-01 … K-12, iş sırası P0 … P3). Denetim derleyiciyi çalıştırmadan, kaynak paketini okuyarak yapılmıştı; bu bölümdeki her satır ise **gerçek derleyicide altı yolda denendi** (123 küçük program; düzeltme turunda eklenen `THIS`/`ME`, kurucu zinciri, boş gövde ve `FUNCTION` sonucu vakalarıyla birlikte; vakalar `tools/kitap/kilavuz_v2/yoklama/iddia_oop_20261016/`, ham sonuçlar `docs/kitaplar/_ortak/oop_partisi_20261016/`). İş planı: `ai_koordinasyon/OOP_DUZELTME_PLANI_20261016.md`. Yeni kayıtlar S-570 … S-599.

### 11.13.1 Denetim bulguları gerçekte nasıl çıktı?

| Bulgu | Denetimin iddiası | Altı yolda ölçüm (`20261014_0253`) | Kayıt |
|---|---|---|---|
| K-01 MIR `DELETE_OBJECT` | yalnız olay yazıyor, nesneyi öldürmüyor | ✔ doğru; ama asıl durum daha derin: **`DELETE` komutu o işlemi hiç üretmiyor** (statik yıkıcı zinciri + «değişken = 0»), ve **MIR boş başvuruyu (`0`) programın ilk nesnesine çözüyor**: boş değişkenden okumak başka nesnenin alanını verir, yazmak onu bozar (yeni bulgu). **Kaynakta düzeltildi (S-570, S-574):** `DELETE` artık nesneyi gerçekten öldürür | G-NESNE-37 (S-570), G-NESNE-20 |
| K-02 JS silinmiş nesne | `fieldLoad/fieldStore` canlılık sormuyor | ✔ doğru (`undefined`); `DELETE` hiç `objectDelete` çağırmadığından `__uxbDeleted` hiç ayarlanmıyor. **Kaynakta düzeltildi (S-573, S-574)** | G-JS-16 (S-573), G-HEDEF-31 |
| K-03 `THIS`/`ME` ayrımı yok | MIR ikisini de sanal seçiyor | ✔ ve daha kötü: AST ikisini de **doğrudan**, MIR/x64/JS/eski AST-x64 ikisini de **sanal** çağırır (üç seviyede `100` ↔ `300`). **Kaynakta düzeltildi:** altı yolda `THIS` doğrudan, `ME` sanal | G-NESNE-24, G-NESNE-46 |
| K-04 sınıf metodunda aşırı yükleme yok | aynı ad üye reddi | ✔ `CLASS: duplicate member name: F`, altı yolda aynı açık ret | G-NESNE-16, G-NESNE-35 |
| K-05 WASM nesne modeli | eksik özellikler **açıkça** reddediliyor | ◐ metin ve ondalık açıkça reddedilir; ama **nesne alanları sessizce `0`** idi — kök neden bulundu (üç yerde yanlış operand tabanı) ve düzeltildi | G-WASM-26 (S-575), G-WASM-1 |
| K-06 `MemoryRef` | ham adresleri eksik izliyor | ✔ ölçüldü: 4096 canlı bölgeden sonra koruma **sessizce kapanır** (4200 dizide bayat işaretçi `11` okur, çıkış 0) | G-TIP-32 |
| K-07 parametreli taban kurucusu | `SUPER(...)` yok | ✔ beş ayrı davranış; `SUPER(5)` WASM ve eski AST-x64'te sessizce yok sayılır. **Kaynakta düzeltildi (S-485, S-487):** altı yolda `SUPER(...)` çalışır | G-NESNE-25, G-NESNE-27 |
| K-08 `UXClazz` profilleri | yalnız üstveri | ✔ (`CLAZZ ACTOR` düz `CLASS` üretir) | G-ARAC-3, G-HEDEF-36 |
| K-09 `MIXIN`/`DECORATOR` | en çok bir karışım | ✔ tek karışım çalışır, iki karışım ve `EXTENDS`'li karışım açık ret | G-HEDEF-39 |
| K-10 JS argümanlar | kurucu argümanları paylaşılıyor | ✔ ve **metot argümanları JS'te tümden düşüyordu** (yeni bulgu) | G-JS-15 (S-571) |
| K-12 yığıt ölçeği | `ReDim Preserve` her ayırmada | ✔ MIR'de 64 000 nesne 60 sn (aşırı doğrusal); AST doğrusal | G-HIZ-4 |
| «`tests/oop_parity` yok» | paketlerde yok | bizde var: 126/126 geçiyordu; ama boş başvuru testleri hiç nesne yaratmadığından G-NESNE-37'yi yakalamıyordu | — |

**Ders:** «Reddetme testi geçiyor» demek özelliğin çalıştığını kanıtlamaz. `neg_null_*` testleri programın ilk ve tek nesnesi olmadan sınadığı için MIR'in sessiz bozulmasını yıllarca göstermedi; yeni testler (`null_read_after_alloc`, `null_write_after_alloc`) önce başka bir nesne yaratır.

### 11.13.2 Tasarım belgesindeki örnekler altı yolda

| Örnek (belgeden) | Sonuç | Neden | Kayıt |
|---|---|---|---|
| `Nokta` + `IF p = NOTHING` | ✖ ölçüm ikilisinde derlenmez: `unknown symbol: nothing`. **Kaynakta düzeltildi:** altı yolda çalışır, `DELETE p` sonrası `p` `NOTHING` olur | `NULL`/`NOTHING` yoktu (Mete kararı: çalışacak; uygulandı) | S-564, S-574 |
| `BankaHesabi` (F64, `PRIVATE`, `ParaYatira`) | AST, MIR, x64 `150`; **JS `100`**; **eski AST-x64 `50`**; WASM ondalık reddi | JS: metot argümanı düşer; eski AST-x64: F64 kurucu parametresi çöp | G-JS-15, G-NESNE-44, G-WASM-7 |
| `Sekil` / `Kare` / `IYazdirilabilir` (F64) | AST, MIR, JS `25`; **x64 ve eski AST-x64 `0`**; WASM ondalık reddi | x64: iki F64 alan çarpımı (`kenar * kenar`) | G-NESNE-43 |
| `Vektor2D` + `MAGIC ADD`, `TOSTRING`; `DIM v3 AS Vektor2D = v1 + v2` | ✖ `DIM class initializer must be NEW` (altı yol); `DIM v3 …` sonra `v3 = v1 + v2` ✔ (tamsayılı sürümle AST, MIR, x64, JS, eski AST-x64 `6`, `4`) | `DIM` başlangıcı yalnız `NEW` | G-NESNE-45 |
| `Ogrenci`: `PROPERTY Puan AS I32 … GET … END GET SET(v) … END SET` | ✖ `PROPERTY SET: unexpected trailing tokens near OP('(')` | `PROPERTY` blok biçimi yok; kısa biçim çalışır | G-HEDEF-3 |
| `Arac.Sür()`, `Yüz()` (Türkçe harfli ad) | Eski ölçüm ikilisinde lexer hatası; **yeni kaynakta düzeltildi**, altı yolda Türkçe ad testi var | Harf eşleme kuralı Bölüm 3.7; kanıt S-579 | G-DIL-19 |
| `ANDALSO` | ✔ AST, MIR, x64, JS ve eski AST-x64'te çalışır; WASM'da karşılaştırma sonucu `1` (öbürlerinde `-1`) | `IF` içinde fark görünmez | G-WASM-18 |
| `CLASS AmfibiArac EXTENDS KaraAraci, SuAraci` | ✖ ayrıştırma hatası | çoklu kalıtım yok; karar B | G-NESNE-30, G-HEDEF-40 |
| `SUPER[KaraAraci](t)` | ✖ `statement parse failed near OP('[')` | `SUPER[Taban]` yok | G-HEDEF-40 |
| `CLASS Rapor EXTENDS Belge MIXIN A, B`; `MIXIN … END MIXIN` | ✖ `MIXIN currently supports single-base model` / `CALL: missing (` | tek `MIXIN` sınırı | G-HEDEF-39 |
| `THIS.Value() * 100 + ME.Value()` (`1020`) | ✔ **kaynakta düzeltildi:** altı yolda `1020` (ölçüm ikilisinde AST `1010`, öbürleri `2020`) | `THIS`/`ME` ayrımı uygulandı | G-NESNE-24 |
| `CLASS Depo<T>` | ✖ `CLASS: field identifier expected near OP('<')` | jenerik sınıf yok | G-HEDEF-4 |
| `s IS Kare`, `s AS Kare` | ✖ `missing THEN near KEYWORD('IS')` | `IS`/`AS` yok; `INSTANCEOF` yalnız AST | G-HEDEF-32, G-NESNE-36 |
| `CASE IS k AS Sekil` | ✖ `CASE IS: relational operator expected` | desen eşleme yok | G-HEDEF-33 |
| `USING f AS Akis = NEW Akis() … END USING` | ✖ `USING: unexpected trailing tokens near KEYWORD('AS')` | `USING` bugün **ad uzayı içe aktarımıdır**; RAII bloğu aynı sözcüğü ister | G-HEDEF-34 |
| `ACTOR CLASS`; `CLASS DATA_PARALLEL`; `BORROWED n AS Nokta` | ✖ ayrıştırma hataları | uygulanacak hedef; kaynakta henüz yok (Mete 2026-10-18) | G-HEDEF-36, G-HEDEF-37, G-HEDEF-38 |
| `IMPLEMENTS` yazmadan arayüze sınıf vermek (yapısal arayüz) | AST, MIR `4`; x64, JS, WASM, eski AST-x64 derleme ya da çalışma anı hatası | anlamsal denetim `IMPLEMENTS`'e bakmıyor | G-NESNE-41, G-HEDEF-35 |

### 11.13.3 Çoklu kalıtım (B) ve çakışma denetimi: kısa özet

Mete (2026-10-16): «B ile devam» ve «aynı isimde iki metot varsa çakışma olabilir; miras alan sınıf bazı anahtar kelimelerle metotların birleştirilmesini durduramaz mı?» **Cevap: evet.** İlke: **derleyici aynı adlı iki üyeyi asla sessizce birleştirmez.** Çakışma varsa program derlenmez (`UXB_AMBIGUOUS_MEMBER`); miras alan sınıf kararını **yazar**:

| Cümle | Anlamı |
|---|---|
| `OVERRIDE METHOD Sur() … END METHOD` | kendi metodunu yazar; iki tabanınkine `SUPER[Taban].Sur()` ile ulaşır |
| `PREFER KaraAraci.Sur` | `Sur` adı KaraAraci'nın metodudur; öbürü bu sınıfın yüzeyinde görünmez |
| `RENAME SuAraci.Sur AS SuSur` | sudaki metot yeni adıyla kalır; ikisi de kullanılabilir |
| `EXCLUDE SuAraci.Sur` | tabanın o üyesi bu sınıfa alınmaz |

```basic
CLASS Amfibi EXTENDS KaraAraci, SuAraci     ' ◇ HEDEF: bugün çalışmaz
    PUBLIC
    RENAME SuAraci.Sur AS SuSur              ' Sur() karadaki, SuSur() sudaki
END CLASS
```

`PREFER/RENAME/EXCLUDE` **bağlamsal sözcüklerdir** (yalnız sınıf gövdesinde satır başında anlam taşırlar); yeni ayrılmış sözcük oluşturmazlar. Ortak taban (elmas) bir kez saklanır; ortak tabandaki metodu yalnız bir kol geçersiz kıldıysa o kol kazanır (çakışma yok). Taban kurucusu parametre istiyorsa `SUPER[Taban](...)` yazılmalıdır (yoksa `UXB_BASE_CTOR_REQUIRED`). Uygulama aşamaları: M0 tek kalıtımı altı yolda eşitle → M1 ayrık hiyerarşilerde `EXTENDS A, B` → M2 elmas → M3 karışımlar (G-HEDEF-39). Kabul testleri T1 … T20 ve tüm kurallar: `docs/tasarim/UXB_S555_COKLU_KALITIM_B_VE_CAKISMA_DENETIMI_20261016_TR.md`. Kayıtlar: G-NESNE-30 (S-555), G-HEDEF-40 (S-595).

### 11.13.4 Bu turda kaynakta düzeltilenler

Otuz dokuz hızlı ve yerel düzeltme (ve bir kısmi düzeltme) yapıldı, her biri `tests/oop_parity` içine eklenen testle altı yolda doğrulandı. **Bu kılavuzun ölçüm ikilisi `20261014_0253` olduğundan, yukarıdaki sütunlar o ikiliyi gösterir; düzeltmeler yeni ikilide (`bin\uxb_oop1049.exe`) geçerlidir ve kılavuz bu ikiliyle yeniden ölçülene kadar «düzeltildi» olarak anılır.**

| Kayıt | Düzeltilen | Nasıl |
|---|---|---|
| G-NESNE-37 (S-570) | MIR'de boş başvuru ilk nesneye düşüyor | boş başvuru artık tutamaçsız (`-1`); alan okuma ve yazma önce canlılığı sınar |
| G-JS-15 (S-571) | JS'te metot argümanları düşüyor | argümanlar tek dizi olarak geçirilir; `banka_hesabi`, `arayuz_coklu` doğru çıktı verir (G-JS-3, G-JS-13 de bununla kapanır) |
| G-NESNE-38 (S-572) | `ABSTRACT/FINAL/SEALED CLASS` ayrıştırılamıyor | sözcük çözümleyici sonraki sözcüğü kimliğe indiriyordu; dağıtıcı artık metne göre eşler; soyut tipli değişkeni reddeden yanlış denetim kaldırıldı |
| G-JS-16 (S-573) | JS'te boş nesneden alan okuma sessiz | artık hata, ileti ortak ifadeyi taşır |
| G-WASM-26 (S-575) | WASM'da nesne alanları `0`, kurucu ve sanal çağrı argümanları kayıp | üç yerde operand tabanı düzeltildi (`OBJECT_NEW`, `FIELD_STORE`, sanal çağrı) |
| G-NESNE-43 (S-580) | x64'te iki F64 alanın birlikte okunması (`k * k`) `0`/çöp | üye okumasına kayan nokta türü verildi; `FADD/FMUL` seçilir |
| G-NESNE-44 (S-581) | Eski AST-x64'te F64 kurucu parametresi çöp | `NEW` argümanları xmm yazmacına yüklenir |
| G-NESNE-45 (S-584) | `DIM x AS Sinif = ifade` reddi | yalnız `NEW`'ı sınayan kural kaldırıldı; tür adım-3 geçidinde sınanır; AST'nin çalışma sınıfı nesne başlığından okunur |
| G-WASM-27 (S-586) | WASM'da `ME`/`SUPER` geçersiz WAT | `ME` ve `SUPER` alıcıyı (`THIS`) gösterir |
| G-NESNE-41 (S-577) | `IMPLEMENTS` yazmamış sınıf arayüz parametresine verilebiliyor; altı yol ayrışıyor | düz adlı `SUB`/`FUNCTION` çağrısında argümanın sınıfı arayüzü gerçeklemiyorsa derleme hatası (`does not implement INTERFACE`) |
| G-TIP-32 (S-582) | 4096'dan fazla canlı dizide `MemoryRef` koruması sessizce kapanıyor | tablo büyür (65536'ya kadar); dolarsa bilinmeyen adrese NATIVE erişim reddedilir |
| G-HIZ-4 (S-583) | MIR'de nesne ayırma süresi nesne sayısıyla artıyor | yuva tablosu ikiye katlanır (her ayırmada kopya yok); boşta makinede 64 000 nesne 50,6 sn → 33,8 sn, nesne başına süre sabit |
| G-NESNE-24 (S-484) | `THIS`/`ME`/niteliksiz çağrı ayrımı yok: AST üçünü doğrudan, öbürleri üçünü sanal çağırıyor | `THIS.m()` doğrudan, `ME.m()` ve niteliksiz `m()` sanal: örtük `THIS` dönüşümü niteliksiz çağrıyı `ME` yapar; MIR üretimi `THIS` alıcısında sanal yuvaya bakmaz; eski AST-x64 `THIS`'te sanal yuva aramaz |
| G-NESNE-46 (S-596) | AST sanal çağrıyı `SUB` parametresinde ve `ME`'de bildirilen sınıfa göre dağıtıyor | alıcı sınıfı nesne başlığından okunur (sanal dağıtım); sanal olmayan bağlama bildirilen sınıfla; `THIS` doğrudan |
| G-NESNE-40 (S-576) | Kurucu kuralı yalnız `ME.` önekini yakalıyor (sanal olmayanı da reddediyor); `THIS.`/niteliksiz çağrı delik, MIR kurucuda sessiz | kural kurucu **ve yıkıcıda** yalnız **sanal** hedefli `ME`/niteliksiz çağrıyı reddeder; `THIS.m()` ve sanal olmayan çağrı serbest |
| G-NESNE-25 (S-485, kısmen) | Türetilmiş sınıfın kendi kurucusu yoksa MIR taban kurucusunu çalıştırmıyor | zincir kurucusu olmayan sınıfları atlar, kalanları çalıştırır (ara adım; P0.2 ile yerini aşağıdaki satır aldı) |
| G-NESNE-25, G-NESNE-27, G-NESNE-28 (S-485, S-487, S-483) | Parametreli taban kurucusunda altı yol beş ayrı davranır; `SUPER(değer)` yok; `SUPER(...)` olmadan parametreli tabanı kurmak sessiz | taban kurucu çağrısı kurucu gövdesine yazılır: `SUPER(değerler)` ya da derleyicinin eklediği parametresiz çağrı (`SUPER.CONSTRUCTOR(...)`, `semantic_base_ctor.fbs`); kurucusuz türetilmiş sınıfa boş kurucu eklenir; `NEW` yalnız kendi kurucusunu çağırır (altı motorda zincir kaldırıldı); `UXB_BASE_CTOR_REQUIRED` |
| G-NESNE-62 (S-619) | Fazla `NEW` argümanını yalnız AST reddediyor, MIR ve native x64 sessizce atıyor; eksik argüman çalışma anında ya da kod üretiminde durduruyor | `NEW` argüman sayısı kurucunun parametre sayısına eşit olmalı; derleme hatası, altı yolda aynı |
| G-YORDAM-11 (S-597) | Gövdesi boş rutin: AST çöküyor, MIR/x64/JS çağrıyı bulamıyor, eski AST-x64 derlemiyor | `And` → `AndAlso` (AST); boş `SUB`/`FUNCTION`/sınıf rutini MIR ve eski AST-x64'te de üretilir |
| G-JS-17 (S-598) | JS'te hiç yazılmamış alan `undefined` / `nan` | `fieldLoad` türün sıfır değerini döndürür (metin için `""`) |
| G-YORDAM-12 (S-599) | Sonucu atanmayan `FUNCTION`/`METHOD`: x64 çöp, JS `undefined`, WASM derlenmez, eski AST-x64 son değer; `F = değer` ardından başka deyim varsa eski AST-x64 yanlış | sonuç değişkeni girişte türün sıfırıyla başlar (MIR üretimi); eski AST-x64'te işlev adını taşıyan çerçeve yuvası |
| G-NESNE-47 (S-600) | AST, `RETURN` yazmayan sanal/`OVERRIDE` metodun son satırında `unsupported statement kind CLASS_METHOD_SLOT` ile duruyor | üstveri düğümü listesine `CLASS_METHOD_SLOT` eklendi |
| G-NESNE-48 (S-601) | `CALL Yaz()`, `CALL ME.Yaz()`, `CALL THIS.Yaz()` (sınıfın kendi metodu) AST/MIR/x64/JS/WASM'da çalışmıyor; AST sessizce `0` yazıyor | ayrıştırıcı `CALL ME.m()` biçimini ifade yapar; örtük `THIS` geçişi niteliksiz `CALL m()` deyimini `ME.m()` çağrısına çevirir |
| G-JS-18 (S-602) | JS'te metodun `BYREF` parametresi: çökme / sessizce değerle geçiş | çağrı yayıcısı hedef yordamın bildirimine bakar, `BYREF` için `get/set value` kutusu geçirir (WASM ve eski AST-x64 `BYREF`'i açık iletiyle reddeder) |
| G-NESNE-49 (S-603) | Eski AST-x64 `Sınıf.StatikMetot(...)` çağrısını derlemiyor (`symbol yardim.kare not defined`) | sınıf adı alıcı olarak tanınır; statik metot gizli alıcı yuvası olmadan derlenir |
| G-NESNE-50 (S-604) | MIR'de argüman alan `STATIC METHOD` yanlış sonuç (`Say.Topla(3, 4)` → `3`) | çağrılan yordamda `THIS` yoksa argümanlar işlenen 4'ten okunur |
| G-NESNE-51 (S-605) | `STATIC METHOD` içinde örnek alanı/örnek metot adı hiçbir motorda hata vermiyor (AST çalışma hatası, MIR `0`, x64 çöp, JS `undefined`) | örtük `THIS` geçişi statik gövdeleri de gezer; gölgelenmemiş örnek üye adı derleme hatası |
| G-NESNE-52 (S-606) | `Say.Dort()` (örnek metot, sınıf adıyla): yalnız AST çalıştırıyor | anlamsal geçide `SemValidateClassNameCalls`: sınıf adıyla çağrı STATIC metot olmalı, altı yolda aynı ret |
| G-NESNE-53 (S-607) | Niteliksiz statik çağrı (`B()`, `CALL Yaz(2)`, `Fakt(k - 1)`) hiçbir motorda çalışmıyor, WASM sessizce yanlış | niteliksiz statik çağrı `Sınıf.metot(...)` yazılır |
| G-NESNE-54 (S-608) | `x.Iki()` (statik metot, nesne değişkeniyle): native x64 `arg count mismatch` | nesne geçirilmez (MIR üretimi ve eski AST-x64) |
| G-NESNE-55 (S-609) | Eski AST-x64: `PRINT Say.Selam("x")` işaretçiyi sayı yazıyor | sınıf adı alıcılı çağrının sonuç türü çözülür |
| G-NESNE-56 (S-610) | Native x64: statik metotta `BYREF` parametre erişim ihlaliyle çöküyor | statik çağrı genel kullanıcı çağrısı yayıcısına devredildi (BYREF/dizi bilir) |
| G-NESNE-57 (S-611, G-NESNE-16'nın kök nedeni) | Sınıf üyeleri tek sembol kapsamını paylaşıyor: aynı adlı parametre/yerel farklı tipte ya da yöntem adı = başka yöntemin parametresi → geçerli program reddediliyor, sonuç bildirim sırasına bağlı | her üye yordamı kendi sembol kapsamını alır, sınıf kapsamının içine yuvalanır |
| G-YORDAM-13 (S-612) | Parametre adı işlev adıyla aynıysa argüman sıfırlanıyor (AST; ara sürümde MIR, x64, JS, WASM) | parametre kazanır, sonuç değişkeni sıfırlanmaz |
| G-TIP-31 (S-564) | `NULL` ve `NOTHING` yüzeyde yok (altı yolda `unknown symbol`) | iki yazılış aynı boş değerdir (`0`); `PTR`, sınıf ve arayüz tipli değişkene atanır, `=` / `<>` ile sınanır; sayı, metin, mantık değişkenine atamak `UXB_NULL_TYPE` derleme hatası; `CALL(DLL, …)` bağımsız değişkeni olabilir |
| G-NESNE-58 (S-613) | MIR'de boş sınıf/arayüz parametresi boş sayılmıyor (`IF k = 0` yanlış kola gider) | parametre değeri sınıf/arayüz adlı bildirimde olduğu gibi bırakılır; nesne tutamaçları sayı/işaretçiyle karşılaştırılır |
| G-WASM-28 (S-614) | WASM'da boş nesne hatası yalnız `UXB_OBJECT_TARGET_MISSING` kod adı | ileti «… field access / method call on a null object reference» |
| G-HEDEF-31, G-NESNE-20, G-NESNE-22, G-NESNE-23, G-NESNE-26 (S-574, S-472, S-473, S-486, S-431) | `DELETE`: bildirilen tipin yıkıcısı, ölü işareti yok, takma ad erişimi sessiz, yıkıcı sayısı motora göre değişiyor | `MIR_DELETE_OBJECT` üretilir; altı yolda yıkıcı gerçek sınıftan türetilmişten tabana bir kez, nesne ölü işaretlenir (başlık sözcüğü / yuva / nesne tablosu), değişken `NOTHING` olur; bellek geri verilmez |
| G-NESNE-59 (S-615) | `DELETE c.ic` (nesne alanı) ve çıplak `DELETE ic` (sınıf gövdesinde) reddediliyor | alan yolu `IF 1 THEN DIM _UXB_DEL_n …` bloğuna çevrilir (kopyala, sil, alanı `NOTHING` yap); hiçbir motor yeni biçim öğrenmez |
| G-NESNE-60 (S-616) | Yıkıcının içinde yıkılan nesneyi `DELETE` etmek yıkıcıyı sonsuza dek yineliyor | zincir başlarken «yıkılıyor» işareti (AST başlığın ikinci sözcüğü, MIR yuva alanı, JS/WASM bayrağı, native ve eski AST-x64 başlıkta atomik `1`); ikinci `DELETE` etkisiz |

Güncel açık imalat sırası: çok boyutlu CLASS dizisinde REDIM/çalışma anı şekli/parametre aktarımı, karmaşık lvalue ve ++/-- bileşimleri; kurucu hata temizliği, yöntem/kurucu aşırı yükleme ve gerçek geri kazanım; sonra yapısal arayüz, `IS`/`AS`, desen eşleme, kaynak `USING` kapsamı ve çoklu kalıtım. S-336 kalıtımlı yöntem sahibi, S-578 eski AST-x64 arayüz parametresi ve S-585 kök USING kabulü 18 Ekim'de; statik çok boyutlu CLASS kabulü 19 Ekim'de ayrı ikiliyle ölçüldü (11.13.6–11.13.7). Bu ölçümler bütün arayüz/ABI ve dizi biçimlerini kapatmaz. **Mete'nin 2026-10-18 kararı:** yapısal arayüz, `ACTOR CLASS`, `DATA_PARALLEL`, `OWNED`/`BORROWED` dahil bütün deneysel tasarım önerileri de uygulanacak hedeflerdir. Eksik ayrıntı için somut tasarım/imalat/kabul planı hazırlanır; ayrı karar bekliyor denerek ertelenmez. Çalışan kaynak ve altı motor kanıtı gelene dek destek tablosu başarılıya çevrilmez.

### 11.13.5 18 Ekim kaynak ve gerçek yürütme kanıtı

`bin/uxb_codex_20261018_oop1.exe` (SHA256 `e7f89d390716ef10960f18b2b3f70f121c4b61a646c907e8b3e7ba756d08373a`) ayrı derlendi. Eski ölçüm tablosu tarihli referanstır; aşağıdaki yeni ölçüm onunla karıştırılmaz.

| Kayıt | Çalışan kaynak | Yeni kabul kanıtı |
|---|---|---|
| G-NESNE-42 / S-578 | `src/codegen/x64/code_generator.fbs`: arayüz+metot yuvası, gerçekleyici sahibi, başvuru yükleme ve ABI | I32 arayüz parametresi 6 motor; farklı sınıf yerleşimleri; F64 argüman 5 motor (WASM F64 ret); NULL 6 motor hata |
| G-MODUL-8 / S-585 | aynı dosya: kök USING çözümleme, yerel/global öncelik | SUB, FUNCTION ve global gölgeleme: 3 program × 6 motor gerçek çıktı |
| G-TIP-33 / S-627 | `src/type_binding/type_infer_expr.fbs`: arayüz yönteminin bildirilmiş sonuç türü | iki gerçekleyiciyi döndüren FUNCTION: 6 motor `11,22`; aynı adlı iki farklı arayüz sözleşmesi: I32/F64 5 motor `5,3.5` |

`tests/oop_remaining`: 9 program, 54/54 hedef kontrol; 45 gerçek çıktı ve 9 beklenen ret. Retler F64/WASM, NULL ve hâlâ açık S-336 MIR kalıtımıdır; eksik yetenek başarı sayılmaz. Ham komut/çıkış/çıktı: `reports/knowledge_20261018/oop_candidate1`, `oop_extra1`; geniş gerileme ayrıca aynı klasörün `regression` altındadır.

Deneysel hedeflerin imalat sırası ve kabulü: `ai_koordinasyon/OOP_HEDEF_IMALAT_VE_KABUL_20261018.md`. Yapısal arayüz imza eşitliği, aktörün gerçek posta kutusu ve görev yalıtımı, SoA alan dizileri ve sahiplik kaçış denetimi uygulanmadan destek işareti konmaz. SIMD hızlanma çarpanı ölçüm gelene kadar bir vaat değildir.

### 11.13.6 OOP devam imalatı — 18 Ekim

Yeni ayrı aday `bin/uxb_codex_20261018_oop6.exe`, SHA256
`8825a08250a678f6a504c33b9f36cb28c527f91751d463b844d0ff429fa2172b`.
Bu bölüm, üstteki tarihli eski ölçüm tablosunu yeniden ölçülmüş saymaz.

* **S-336 / G-NESNE-7:** MIR gerçek sınıftan tabana yürüyüp en yakın yöntem
  gövdesini bulur; yeniden override yazmak gerekmez. AST sanal tablo kurucusu
  da doğru `CLASS_BASE_REF` kaydını okur; ara sınıf override'ı kaybolmaz.
  `THIS` doğrudan, `ME` sanal ayrımı korunur. Üç seviye ve iki arayüz örnekleri
  `tests/oop_remaining` içindedir; eski 13/18 sonucu yeni adayda 18/18 oldu.
* **S-617 / G-NESNE-61:** `DIM arr(2) AS Ic` elemanları başlangıçta NOTHING
  olan nesne başvurularıdır. `arr(0) = NEW Ic()`, `arr(0).n = 7`,
  `arr(0).Say()` ve `t = arr(0)` aynı nesne üzerinde çalışır. `t.n = 8`
  ardından `arr(0).n` de 8 olur. Nesnenin tam yerleşimi korunur; dizi hücresi
  8 bayttır (`SIZEOF(arr)` üç elemanda 24; örnek `Ic` boyutu 16).
* `DELETE arr(i)` gerçek sınıfın yıkıcılarını türetilmişten tabana bir kez
  çalıştırır, aynı elemanı NOTHING yapar. İndeks bir kez değerlendirilir.
  Boş/ikinci DELETE etkisizdir; ölü alias ile alan/yöntem erişimi hatadır.
  Birleşik alan atamasında (`arr(Pick()).n += Rhs()`) RHS önce, indeks sonra
  birer kez hesaplanır. Normal alan ataması gereksiz getter/okuma çalıştırmaz.
* **S-628 / G-WASM-29:** WASM karşılaştırma sonucu -1/0 maskesine çevrilir,
  `NOT` bitleri tersler; iki işaretsiz işlenenin sıralaması işaretsiz MIR
  işlemi kullanır. NULL dizisi elemanında alan okumayan bir yöntemi çağırmak
  da temiz hata verir; yöntem gövdesi çalıştırılmaz.

Sınama kaynakları: `tests/oop_class_arrays` ve `tests/oop_remaining`.
İlk başarısız koşular ve ara adaylar `reports/oop_dev_20261018/` içinde korunur.
Kabul raporu aynı klasördeki `SONUC.md`, imalat planı
`ai_koordinasyon/OOP_UYGULAMA_PLANI_20261018_DEVAM.md` içindedir.
Tek boyutlu sınıf dizisinin kanıtı çok boyut/REDIM, karmaşık zincir veya ++/--
bileşimlerinin tümü için destek kanıtı sayılmaz; bunların ayrı pozitif kapsam
ölçümü sıradadır. Kurucu hata temizliği, aşırı yükleme ve tasarımdaki diğer
OOP/deneysel hedefler açık kalır; bu tur bütün compiler tamamlandı demek değildir.

Son kabul aynı oop6 ikilisinde: OOP 780/780, oop_remaining 72/72 (64 çıktı +
8 beklenen hata), oop_class_arrays 72/72 (48 çıktı + 24 NULL/ölü alias hatası).
İlgili beş model paketi ayrıca 191/191; tekilleştirilmiş toplam **1115/1115**.
18 Ekim kabulünde aktif `bin/uxb.exe`, oop6 ile aynı hash'ti; 19 Ekim güncel ikili geçişi 11.13.7 ve son raporda ayrıca belirtilir. Eski ikililer ayrı korunur. Disk kesintisi
ve kayıpsız sıkıştırmayla devam kanıtı SONUC.md içinde açıklanır. Retler eksik
özelliğin çalışması olarak yorumlanmaz; 197 eski kitap örneği yeniden ölçülmüş
sayılmaz.

### 11.13.7 Çok boyutlu CLASS dizisi — 19 Ekim kaynak kabulü

G-NESNE-63 / S-629: tamsayı literal/aritmetik sınırlarla bildirilen 2D/3D
sınıf dizisi altı yürütme yolunda aynı başvuru hücresi sözleşmesini kullanır.
Her eksen kendi alt/üst sınırıyla denetlenir; yanlış eksen başka bir geçerli
hücreye taşınamaz. İndeksler bir kez, soldan sağa hesaplanır. Dizinin hücresi
nesnenin kendisi değil, 8 baytlık başvurusudur; nesne ayrı `NEW` ile kurulur.

İlk statik kabul ikilisi `bin/uxb_codex_multidim_20261018_9.exe`, SHA256 `10962ba92909fd977a06fd71224c5e5dad6e90c4fb9697455f91b5c3e0acbad8`.
`tests/oop_multidim` 13 kaynak/altı motor: **78/78**; 53 doğru çıktı,
24 sınır/NULL/rank hata denetimi ve 1 ayrı WASM F64 destek kapısı.
Bu son ret F64 çalışması olarak sayılmaz. Ana ikiliye geçiş ve geniş gerileme
kanıtı `reports/oop_multidim_20261018/SONUC.md` ve `promotion.json` içindedir;
bu tarihli aday kabulü eski ölçüm tablolarına yeni sonuç uydurmaz.

| Gerçek kaynak | Doğrulanan davranış |
|---|---|
| `matrix_alias_delete.uxb` | negatif alt sınır, yöntem, alias, DELETE: 8 / 9 / -1 / 1 |
| `cube_local.uxb` | yerel 3D alıcı: 32 |
| `shape_queries.uxb` | kaynak eksenlerinde LBOUND/UBOUND; 12 başvuru hücresi SIZEOF 96, sınıf SIZEOF 16 |
| `index_order_once.uxb` | bileşik atama/DELETE indeks sırası: 7 / 12 / 1212 / -1 |
| `virtual_receiver.uxb` | bildirilen tipe göre sabit çağrı 10, gerçek sınıfa sanal dağıtım 21 |
| `shadow_shapes.uxb`, `recursive_local.uxb` | yerel/global şekiller ayrı; her özyineleme kendi yerel dizisini tutar, Topla(3) sonucu 60 |
| `float_field.uxb` | İlk aday9: beş motorda 1.5 / 3.75, WASM S-150 ret. 19 Ekim tip/metin aday7: altı motorda gerçek 1.5 / 3.75 (11.13.8) |
| `axis_oob`, `axis_lower_oob`, `null_matrix_read`, `wrong_rank` | sınır, boş alıcı ve yanlış eksen sayısında sıfır olmayan çıkış ve gerçek tanı |

Kaynak şekli `CLASS_ARRAY_SHAPE` üstverisinde korunur; ortak ön uç denetimli
row-major indekse indirir. Yerel dizi benzersiz bağ taşır; MIR yerel ARRAY
bağı ve native çağrı çerçevesi descriptoru üst çağrının deposunu korur.
Legacy alan RHS değeri alıcı çağrısında saklanır; JS/WASM hostları sınırı denetler.

**Bu tarihli statik kabulün sınırı:** Dinamik REDIM/PRESERVE ve parametreler
bu ölçümde henüz yoktu; yeni kaynak sözleşmesi ve kabul 11.13.9'dadır.
Genel karmaşık lvalue/++-- taraması, nesil/geri kazanım ve diğer OOP tasarımları
ayrıca açıktır. F64 WASM ret kapsamının yerini 11.13.8'deki gerçek kabul almıştır.
Plan ve alt adımlar
`ai_koordinasyon/OOP_COK_BOYUTLU_IMALAT_20261018.md` M1–M7;
karar/sorun/test bağlantılarının güncel girişi `ai_koordinasyon/CANLI_TAKIP.md`.

**19 Ekim aynı ikilide geniş gerileme:**
OOP 780/780, ilgili modeller 377/377, çok boyutlu CLASS 78/78; tekilleştirilmiş toplam **1235/1235**. Retler özellik desteği sayılmaz; compatibility üçlüsü ve tekrar edilen problar toplama eklenmez. Ham kanıt `reports/oop_multidim_20261018/acceptance.json` ve `SONUC.md` içindedir. Son belge kapısı ve ana ikili terfisi ayrıca aynı klasörde kaydedilir.

**19 Ekim ana ikili geçişi:** `bin/uxb.exe`, kabul edilen aday9 ile aynı SHA256 `10962ba92909fd977a06fd71224c5e5dad6e90c4fb9697455f91b5c3e0acbad8` değerindedir. Eski oop6 ayrı korundu. Aktif yoldan AST/MIR özyineleme çıktısı 60 olarak yeniden sınandı; bu iki geçiş kontrolü toplam kabul sayısına eklenmedi.


### 11.13.8 19 Ekim WASM tip/metin imalatıyla genişleyen OOP kabulü

`bin/uxb_codex_wasm_types_20261019_7.exe`, SHA256
`030532dda65f5e19d354fc2f6e7c4ea7fbfab851763231457f55275ef3bae11d`.
Bu ölçüm 11.13.5–11.13.7'deki tarihli ikililere geriye yazılmaz.

| OOP kapsamı | Gerçek sonuç / kalan |
|---|---|
| G-NESNE-42/S-578 F64 arayüz argümanı | Altı motorda `7`; WASM ret kaldırıldı, gerçekten yürütüldü |
| G-TIP-33/S-627 farklı I32/F64 arayüz sözleşmeleri | Altı motorda `5,3.5`; WASM sonucu tamsayıya kesilmez |
| S-629 statik çok boyutlu CLASS | Aynı son ikiliyle 78/78; artık 54 gerçek çıktı + 24 gerçek tanı, F64 ret vektörü yok |
| `float_field.uxb` | 2D CLASS elemanının F64 alanı/yöntemi/bileşik ataması altı motorda `1.5,3.75` |
| F64 kurucu/sanal metot | `1.25,3.125` altı motor gerçek çıktı (`float_ctor_virtual`) |
| STRING sınıf alanı/kurucu/metot sonucu | `kept,kept!,kept!` altı motor gerçek çıktı (`text_class`) |

Geniş OOP **780/780**, `oop_remaining` **72/72**, `oop_class_arrays`
**72/72**, `oop_multidim` **78/78**. Ham sonuç, çıktı/çıkış/artifact kimlikleri
[tip/metin imalat raporuna](../../reports/wasm_types_20261019/SONUC.md) bağlıdır.
Normal nesne başvurusu, alan taşınması ve bu kabul; REDIM/M7, ownership,
kurucu hata temizliği, geri kazanım veya bütün deneysel hedeflerin kapanışı değildir.
WASM metin/ondalık kaynak tasarımı ve açık tip/metin kapsamı Bölüm 21.13'tedir.

### 11.13.9 Dinamik CLASS dizisi, REDIM ve PRESERVE

`DIM a(lo TO hi, ...) AS Cell` sınırları yürütme anında belirlenebilir.
Her sınır soldan sağa bir kez değerlendirilir ve I32 tamsayı olmalıdır.
Eksen aralığı ters olamaz; toplam başvuru deposu 2 GiB sınırını aşamaz.
Her eksen kendi aralığında denetlenir; başka eksendeki geçerli hücreye
kayarak sınır dışı erişim gizlenmez. Rank, toplam ve eksen aralıkları
canlı şekil bilgisidir; LBOUND/UBOUND/SIZEOF son yürütülen şekli kullanır.
SIZEOF, sınıf nesnelerinin toplamı değil başvuru hücrelerinin byte sayısıdır
(hücre başına 8 byte).

REDIM rank ve eleman sınıfını değiştirmez. PRESERVE olmadan yeni hücreler
NULL'dır. PRESERVE ile yalnız eski ve yeni şeklin **koordinat kesişimi**
korunur; düz depodaki aynı sıra numarası kopyalanmaz. Yeni hücreler NULL
olur. Kaybolan hücre nesneyi DELETE etmez; nesneye verilmiş başka başvuru
geçerliliğini korur. Şekli değişen dizinin hücresine eski adresle erişim
kalıcı bir başvuru değildir.

`AS Cell[]` parametresi aynı canlı dizi ve şekli alır; yordamda REDIM
çağıranın dizisini değiştirir. DECLARE, CALL ve başka yordama iletme aynı
şekli taşır. Global diziye SUB içinden REDIM, yerel diziler, gölgeleme ve
özyineleme ayrı kabul kaynaklarıyla sınanır. Örnek kaynak
`tests/oop_redim/global_sub.uxb`:

```basic
CLASS Cell
 PUBLIC
 value AS I32
END CLASS
DIM a(1 TO 1, 2 TO 2) AS Cell
SUB Grow()
 REDIM PRESERVE a(0 TO 2, 1 TO 3) AS Cell
END SUB
a(1,2) = NEW Cell()
a(1,2).value = 19
CALL Grow()
PRINT a(1,2).value
PRINT a(0,1) = NULL
PRINT UBOUND(a,1)
PRINT SIZEOF(a)
```

Beklenen çıktı `19`, `-1`, `2`, `72`. Ortak ön uç, canlı şekli ve
kesişim kopyalama döngülerini üretir; her motor gerçek dizi deposunu
boyutlandırır. Son ikili/hash, pozitif çıktı ve ayrı hata denetimlerinin
sayımı `reports/nul_redim_print_20261019/SONUC.md` içindedir; önceki statik
ölçümlere geriye yazılmaz. M7 adımları
`ai_koordinasyon/OOP_COK_BOYUTLU_IMALAT_20261018.md` içinde izlenir.
Genel sahiplik/geri kazanım, kurucu hata temizliği, aşırı yükleme ve bütün
karmaşık lvalue/++-- biçimlerinin kabulü ayrı açık hedeflerdir.


### 20 Ekim son ikili kabulü

Compiler19 SHA256 `7308c7a4235ec9d54c6022787dc90979b3624d706e28b83c0027eb3c47417bda`, ayrı runtime4 `4a934e99650c2cc4bd17a53dbbc0d45b2a0ac5071c204bb092a289ce68a96c52`.
Hedef paketler 315/315 (279 gerçek çıktı + 36 hata); geniş OOP 780/780;
13 model paketi 501/501. Tekilleştirilmiş toplam **1596/1596**.
M7 114/114 = 78 çıktı + 36 hata; statik CLASS 78/78 = 54 çıktı + 24 hata.
PRINT 24/24 ham stdout; NUL 36/36; tip/metin 138/138; görev NUL 3/3.
Native async 54/54, C ABI 18/18, WASM host text kapalı 5/5 ve strict
S-021 bellek 28/28 ikinci kez toplama eklenmez. Kaynak ve gerçek
çıktı/exit/hash kanıtı `reports/nul_redim_print_20261019/acceptance.json`.
Eski 197 kitap örneği bu tur topluca yeniden yürütülmüş sayılmaz.
Yerel TYPE[] parametre desteği S-103, genel lifecycle, Unicode S-289,
geniş tipler ve kalan tasarım/deneysel hedefler ayrıca açıktır.
