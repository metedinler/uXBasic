# 17. Önişlemci: derlemeden önce kaynağı yazan dil

Bu bölüm, `%%` ile başlayan **önişlemci yönergelerini** anlatır. Derleyici programınızı okumadan önce bu satırları çalıştırır; geriye düz bir uXBasic metni kalır.
Yani önişlemci, **programı yazan program**dır: makro açar, koşula göre satır siler, aynı gövdeyi tipler üzerinde çoğaltır, dış dosyadan veri içeri alır.

> **Tarihsel başlangıç ölçümü.** Önceki kaynak listesindeki 125 yönergenin her biri `bin\uxb_kilavuz_20261007.exe` ile sınanmış (2026-10-08), sonuç Ek C'ye ve Ek G'ye (G-ONISLEM-1 … 20) yazılmıştır; önişlemci çıktısı ayrıca `bin\uxb_kilavuz_20261014_0253.exe` ile 296 külliyat vakasında yeniden üretilmiştir: genişletilmiş kaynak her vakada aynıdır; yalnız 6 vakada çıkış kodu 0'dan 1'e döner, çünkü genişletilmiş kaynak parantezsiz çağrı içerir ve `lex` aşaması onu `UXB_CALL_PAREN_REQUIRED` ile reddeder (S-440, Ek K.5). 21 Ekim ortak motor adayında PP çıkarılınca liste124 oldu; bu dilimin taze test kapsamı17.3 ve sonuç raporunda ayrıdır.
> Etiketler: ✔ çalışıyor · ◐ kısmi · ◌ kayıt (kabul edilir, çıktıyı değiştirmez; 25 Ekim 2026'dan beri hiçbir yönergede yoktur, S-672) · ✖ eksik.

## 17.1 Önişlemci nerede çalışır?

```text
  .uxb kaynağı  →  ÖNİŞLEMCİ (%% satırları)  →  sözcük çözümleyici  →  ayrıştırıcı  →  AST → MIR → x64 / JS / WAT-WASM
                         ↑                                                                   
          bu bölümün konusu: burada metin yazılır, hedef henüz bilinmez
```

* Önişlemci **hedeften bağımsızdır**: aynı genişletilmiş metin AST, MIR, x64, JS ve WAT-WASM hattına gider. Bu bölümdeki örneklerin hepsi AST, MIR, x64 ve JS'te aynı çıktıyı verir
  (WASM'da yalnız metin yazdırmayan örnekler çalışır; sebep önişlemci değil, WASM'ın metin desteğinin olmamasıdır, Bölüm 21).
* Önişlemci **metin düzeyinde** çalışır; uXBasic'in tiplerini, işlevlerini bilmez. Ürettiği metin sonradan normal kurallara göre denetlenir.
  Bu yüzden önişlemcinin yaptığı hata, çoğu zaman bir sonraki aşamada başka bir iletiyle (örn. `unknown symbol`) görünür.
* Önişlemcinin ne ürettiğini görmek için:

```bash
uxb lex program.uxb --preprocessed-out genisletilmis.txt
```

`genisletilmis.txt` dosyasında hiçbir `%%` satırı kalmaz. Bir makro ya da döngü beklediğiniz gibi çalışmıyorsa **ilk bakılacak yer** burasıdır.

## 17.2 Genel kurallar

| Kural | Açıklama |
|---|---|
| Yönerge satırın başında yazılır | `%%DEFINE ...`; önünde boşluk olabilir. Satırın ortasında yönerge olmaz |
| Yönerge adı büyük/küçük harf duyarsızdır | `%%define`, `%%Define`, `%%DEFINE` aynıdır; makro adları da öyle |
| Yorum ve metin sabiti içinde etkisizdir | `REM %%DEFINE X 1`, `' %%DEFINE X 1` ve `"%%DEFINE X 1"` yönerge **değildir** |
| Yönerge **tek satırdır** | `_` ile satır devamı yönergede çalışmaz; satır sonuna `'` yorumu da yazmayın, yorum makro değerine girer (G-ONISLEM-20) |
| Makro yalnız **bütün sözcük** olarak değişir | `N` makrosu `NN` ya da `N1` içinde değişmez; metin sabitinin içinde de değişmez (`"merhaba AD"`) |
| Makrolar tek geçişte açılır | Makro değerinin ya da gövdesinin içindeki başka makro adı açılmaz (G-ONISLEM-9) |
| Makro tablosu çeviri birimi boyunca paylaşılır | Ana dosya ile INCLUDE başlıkları birbirinin nesne makrolarını görür; yeni PreprocessRun çağrısında tablo sıfırlanır (S-632 / G-ONISLEM-19 giderildi) |
| Üretilen `%%` satırı yeniden işlenir | `%%FOREACH` gövdesi `%%DEFINE`, `%%IF`, `%%INCLUDE` ya da iç içe döngü üretirse bunlar da çalışır |
| Bilinmeyen yönerge **hatadır** | `META_UNKNOWN_DIRECTIVE: AD` ile derleme durur; yanlış yazılan ad sessizce geçmez |

## 17.3 Tek ortak komut uzayı

21 Ekim imalat adayında A/B ayrımı kaldırıldı (S-321/G-ONISLEM-15).
Makro, koşul, INCLUDE, manifest/paket komutları ve ham bloklar aynı motora gider.
`%%PP A`, `%%PP B`, `--pp` ve `--preprocessor` diye bir yönerge ya da seçenek **yoktur**: `%%PP A` herhangi bir bilinmeyen
yönerge gibi `META_UNKNOWN_DIRECTIVE: PP` ile, `--pp` ve `--preprocessor` bilinmeyen CLI seçeneği olarak reddedilir
(S-671: ayrı bir "kaldırıldı" iletisi de, "ilk 80 satırda küme seçilir" kuralı da kaldırıldı). Eski kaynaklardan bu satırları
ve seçenekleri silin. Ham JS/WAT izinleri, SAFE_PATHS ve hedef politikaları uygulanmaya devam eder.

Kaynak listesi124 başlıktır; tanınan ad sayısı eksiksiz özellik sayısı değildir.
Önceki125 ad ve B etiketi eski derleyicilerin tarihsel ölçümüdür. Bu dilimin
kapsam ve sonuçları `reports/mir_pp_20261020/SONUC.md` içindedir; eski197 kitap
örneği veya296 PP vakasının tümünün yeniden yürütüldüğü iddia edilmez.

**Hedef:** REM META aynı PP işleyicisini kullanacak. Bu bağlantı henüz yoktur;
AST/MIR sorgu/patch/bootstrap ileri hedeflerdir, çalışan komut olarak sunulmaz.

**Güncel durum:** `PATCH_BLOCK` ailesinin kontrollü artifact yolu uygulanmıştır.
`DATA_*` ailesi manifest/asset sözleşmesi olarak uygulanmıştır; `USE`, `POST`,
`TEMPLATE_FILE`, `TEMPLATE_PARAM` ve `TEMPLATE_APPLY` de uygulanmıştır.
Runtime veri sorgu/dönüşüm özellikleri ayrı kapsamdır. Uygulanmamış komutlar çalışan özellik gibi
sunulmaz.

### 17.3.1 Kontrollü artifact yamaları (S-406 alt işi)

Browser artifact üretirken paket kökü altında bulunan bir dosya, shell komutu
çalıştırmadan yama alabilir:

```basic
%%PATCH_BLOCK "index.html"
%%PATCH_FILE "index.html"
%%PATCH_REPLACE "eski metin" "yeni metin"
%%PATCH_PREPEND "başlangıç"
%%PATCH_APPEND "son"
%%PATCH_END
```

`PATCH_FILE` sonraki işlemler için hedefi değiştirir. `PATCH_REPLACE` tüm
eşleşmeleri değiştirir; `PREPEND` ve `APPEND` metni dosyanın başına/sonuna
ekler. Mutlak yollar, `..` ve sürücü yolu reddedilir. Tüm işlemler bellekte
başarılı ayrıştırıldıktan sonra yazılır; eksik hedef veya bilinmeyen işlem
derlemeyi `PREPROCESSOR_PATCH_*` tanısıyla durdurur. Kabul kanıtı:
`tests/kv_codex/s406_patch_block.uxb` (MIR/x64/JS/WASM pozitif) ve
`s406_patch_block_negative.uxb` (dört motor güvenli yol reddi).

## 17.4 Tanımlar ve makrolar

Makro, bir adı başka bir metinle **yer değiştirme** işlemidir. Önişlemcinin en temel aracıdır.

| Yönerge | Ne yapar? | Ne zaman seçilir? |
|---|---|---|
| `%%DEFINE AD değer` | Makro tanımlar; değer yazılmazsa `1` olur | Sabit, bayrak, küçük metin parçası |
| `%%SET AD = değer` | `DEFINE` ile aynı etki, `=` ile yazılır | Ayar benzeri değerler (okunaklılık için) |
| `%%MACRO AD(p1, p2) gövde` | Parametreli makro | Kısa ifade kalıpları |
| `%%UNDEF AD` | Makroyu siler | Belirli bir noktadan sonra adı serbest bırakmak |
| `%%ALIAS {eski} AS {yeni}` | Bir sözcüğü başka sözcüğe eşler | Anahtar sözcüğe ikinci ad vermek; döngü yaratan eşleme hata verir |
| `%%EVAL AD = değer` | Sayı sabitini ya da makro değerini kopyalar (◐ hesap yapmaz, G-ONISLEM-10) | Bir makronun değerini yeni ada kopyalamak |
| `%%ENV "ORTAM" AS AD` | Ortam değişkenini makro yapar | Derleme makinesinin ayarını okumak |

Önemli ayrımlar:

* **Fonksiyon değil, metin:** makro çalışma anında çağrılan bir işlev değildir; kaynağa **harfi harfine** yerleşir. Bu yüzden işlem önceliği korunmaz:

{{ORNEK:60_kv_onislemci/makro_parantez_tuzagi|baslik=Parantezsiz makro işlem önceliğini bozar}}

* **`DEFINE` değeri ve tırnak:** değerin başındaki ve sonundaki çift tırnak atılır (G-ONISLEM-8). Metin sabiti istiyorsanız değeri parantez içine alın:

{{ORNEK:60_kv_onislemci/metin_makro|baslik=Metin değerli makro}}

* **Makro içinde makro yok (G-ONISLEM-9):** `%%DEFINE B A` yazıp `B`'yi kullanırsanız `A` olarak kalır. İhtiyacınız varsa değeri doğrudan yazın ya da `%%FOREACH` ile üretin.

{{ORNEK:60_kv_onislemci/define_makro_if|baslik=DEFINE, MACRO ve IF bir arada}}

## 17.5 Koşullu derleme

Koşul yönergeleri, seçilmeyen kolu **derleyiciye hiç göstermez**; yani o kolda yazılan kodun doğru olması bile gerekmez.

| Yönerge | Neyi karşılaştırır? | Bilinmesi gereken |
|---|---|---|
| `%%IF koşul` | Doğruluk ve **eşitlik** | Yalnız şunlar: `TRUE`, `FALSE`, sayı, makro adı (değeri 0 değilse doğru), `a == b`, `a != b`, `a <> b`, `a = b` |
| `%%IFN a işleç b` | **Sayıları** | `==`, `!=`, `<`, `<=`, `>`, `>=` ya da tek değer. Adı "değil" demek **değildir**; "sayısal if" demektir |
| `%%IFC a, b` | İki **metni** | Makroysa değerini alır, büyük/küçük harf farkı yoktur, virgül tam bir tane olmalıdır |
| `%%ELIF koşul` | Hem sayı hem metin | Sayılar `IFN` gibi, metinler `==`/`!=` ile karşılaştırılır |
| `%%ELSE`, `%%ENDIF` | — | Her `%%IF` bir `%%ENDIF` ile kapanmalıdır (eksikliği sessizce geçer, G-ONISLEM-3) |

**En büyük tuzak (G-ONISLEM-1):** `%%IF W >= 640` ya da `%%IF A AND B` ya da `%%IF NOT A` hata vermez; koşul **sessizce yanlış** sayılır.
`%%IF`'in bildiği biçimler yukarıda yazılanlardan ibarettir. Büyüktür/küçüktür için `%%IFN`, "ve" için iç içe `%%IF`, "değil" için `%%ELSE` kullanın.
`%%ASSERT_META` da aynı zayıf değerlendiriciyi kullandığından orada da yalnız eşitlik yazın.

{{ORNEK:60_kv_onislemci/ifn_ifc_elif|baslik=IFN, IFC ve ELIF}}

| Benzer ikili | Fark |
|---|---|
| `%%IF` ve `%%IFN` | `IF` eşitlik/doğruluk; `IFN` sayı karşılaştırması |
| `%%IFC` ve `%%IF a == b` | `IFC` her iki tarafı makro olarak çözer ve tam olarak bir virgül ister; `IF a == b` tek işleçle aynı işi görür |
| `%%IFN` ve `%%ELIF` | `ELIF` zincirin ortasında hem sayıyı hem metni sınar; `IFN` zinciri **başlatır** |

## 17.6 Döngüler ve kod üretimi

Döngüler, bir gövdeyi **metin olarak çoğaltır**. Çalışma anında hiçbir döngü kalmaz; sonuç, el ile uzun uzun yazılmış gibi görünür.

| Yönerge | Biçim | Değişken | Sınır |
|---|---|---|---|
| `%%FOR` … `%%ENDFOR` ya da `%%NEXTMETA` | `%%FOR K = 1 TO 10 [STEP 2]` | `{{K}}` | En çok 100 000 tur; adım 0 olamaz |
| `%%FOREACH` … `%%ENDFOREACH` ya da `%%NEXTMETA` | `%%FOREACH AD IN (a, b, c)` | `{{AD}}` | Liste parantezli ve virgüllüdür (G-ONISLEM-11) |
| `%%REPEAT n` … `%%ENDREPEAT` | `%%REPEAT 5` | `{{INDEX}}` (1'den) | En çok 100 000 |
| `%%REPEAT [n]` … `%%UNTILMETA koşul` | `%%REPEAT 10` … `%%UNTILMETA {{INDEX}} >= 3` | `{{INDEX}}` (1'den) | Son-koşullu: koşul her turdan **sonra** sınanır; `n` yoksa 100 000 tur sınırı (aşılırsa hata) |
| `%%BREAK` / `%%CONTINUE` | Gövdede tek başına satırda; genellikle `%%IF` içinde | — | Döngü dışında hata verir |

* **Döngü değişkenini her zaman `{{AD}}` ile yazın (G-ONISLEM-2).** `%%K` biçimi de çalışır, ama değişken adı bir yönergenin başıyla çakışırsa (örn. `I` → `%%IF`) o yönergeyi bozar.
* İç içe döngü ve döngünün içinde `%%IF`, `%%DEFINE`, `%%MACRO`, `%%INCLUDE` yazılabilir; üretilen satırlar yeniden işlenir.
* Büyük döngüler çok yavaştır (G-ONISLEM-12): 2 000 tur yaklaşık 2 saniye sürer. Büyük tabloları çalışma anında doldurun.
* **✔ Kapandı (G-ONISLEM-11, S-669; kaynakta, `k1022p` ve sonrası):** `%%NEXTMETA` bir `%%FOR` ya da `%%FOREACH` döngüsünü kapatır (`%%ENDFOR`/`%%ENDFOREACH` ile aynı iş, BASIC'teki `NEXT` gibi); `%%UNTILMETA koşul` bir `%%REPEAT`'i kapatır ve döngüyü **son-koşullu** yapar: her tur önce tam işlenir (makrolar, koşullar, iç döngüler), sonra koşul `%%ELIF` ile aynı değerlendiriciyle sınanır (sayılar `>= <= == != > <`, metinler `==`/`!=`); doğruysa döngü biter. `%%REPEAT n` ile birlikte `n` en çok tur sayısıdır; `n` yazılmazsa 100 000 turluk sınır uygulanır ve koşul hiç doğru olmazsa `PREPROCESSOR_REPEAT_ITERATION_LIMIT` ile durur. Gövde bir makroyu değiştirirse koşul bunu görür. Her kapanış **en yakın açık döngüye** aittir, döngü türleri ve kapanış yazımları karışık olabilir; `%%FOR`'u `%%UNTILMETA` ile kapatmak `PREPROCESSOR_LOOP_END_MISMATCH`, açık döngüsüz `%%NEXTMETA`/`%%UNTILMETA` `PREPROCESSOR_LOOP_END_WITHOUT_START`, koşulsuz `%%UNTILMETA` `META_UNTILMETA_CONDITION_MISSING` verir. `20261014_0253`'te iki ad "tanınan ama işlevsiz" sayılır, kullanıldıklarında başlangıçsız-kapanış hatası verirdi.
* **✔ Kapandı (G-ONISLEM-21, S-670; kaynakta, `k1022p` ve sonrası):** `%%BREAK` ve `%%CONTINUE` kendi turunun `%%IF` durumuna bakar. `%%IFN {{K}} == 2` / `%%CONTINUE` / `%%ENDIF` yalnız `K` 2 iken turu atlar; yanlış `%%IF` kolundaki `%%BREAK` atlanır; iç içe döngüde yalnız en yakın döngüyü etkiler. Eskiden gövde metin olarak taranır, `%%IF` içindeki `%%BREAK` koşula bakmadan ilk turda döngüyü bitirirdi. Not: `%%IF` yalnız eşitliği bildiğinden `>=` gibi karşılaştırmalar için `%%IFN` kullanın (G-ONISLEM-1).

{{ORNEK:60_kv_onislemci/for_repeat_uret|baslik=FOR, REPEAT ve iç içe FOREACH}}

**Orta düzey kullanım: tablo üretmek.** uXBasic'te dizi ilk değer listesi yoktur (Bölüm 10). Önişlemci, her eleman için bir atama satırı yazarak aynı işi görür:

{{ORNEK:60_kv_onislemci/tablo_uret_for|baslik=Derleme anında kareler tablosu}}

**Orta düzey kullanım: tip başına işlev üretmek.** uXBasic'te aşırı yükleme yoktur (G-YORDAM-1) ve genel (şablon) işlev de yoktur. `%%FOREACH`, aynı gövdeyi her tip için yeniden yazarak şablon etkisi verir:

{{ORNEK:60_kv_onislemci/foreach_tip_uret|baslik=Her tip için ayrı Buyuk işlevi}}

**Üst düzey kullanım: komut tablosu.** Tek bir listeden hem işlevlerin çağrıldığı `SELECT CASE` hem de kullanıcıya gösterilen komut adları üretilir; yeni komut eklemek için listeye ad eklemek yeter:

{{ORNEK:60_kv_onislemci/uretilen_komut_tablosu|baslik=Üretilen dağıtım tablosu}}

## 17.7 Dosya katma ve dış veri

| Yönerge | Katar / okur | Yol nereye göre? |
|---|---|---|
| `INCLUDE "x.uxb"` (düz) | Başka bir kaynak dosyasını yerine yapıştırır | Katan dosyanın klasörü, bulunamazsa üst klasörler |
| `%%INCLUDE "x.uxbh"` | Başlık dosyasını (`.uxbh`, `.uxmh`) yapıştırır | Aynı |
| `%%CONFIG_FILE "yol"` | `ANAHTAR=DEĞER` satırlarını makro yapar | **Çalışma klasörü** |
| `%%EMBEDTEXT "yol" AS AD` | Dosyanın metnini makro yapar | **Çalışma klasörü** |
| `%%EMBEDBASE64 "yol" AS AD` | Dosyayı base64 metni olarak makro yapar | **Çalışma klasörü** |
| `%%HASHFILE "yol" AS AD` | Dosyanın FNV-1a sağlama değerini (onaltılık) makro yapar | **Çalışma klasörü** |
| `%%ENV "ORTAM" AS AD` | Ortam değişkenini makro yapar | — |

* `INCLUDE` **bir kez** katar: aynı dosyayı ikinci kez katarsanız atlanır. Dosyalar birbirini katarsa `LEX_INCLUDE_CYCLE` hatası verilir. `..` ve mutlak yollar `LEX_UNSAFE_INCLUDE_PATH` ile reddedilir.
* `%%INCLUDE` `.uxb`/`.bas` dosyası almaz; verirseniz (ya da dosya yoksa) ileti `LEX_INCLUDE_UNSUPPORTED_SOURCE` olur ve nedeni anlatmaz. Başlıklar için `%%INCLUDE "x.uxbh"`, kaynak için düz `INCLUDE "x.uxb"` yazın (G-ONISLEM-13).
* **Yol tutarsızlığı (G-ONISLEM-13):** `INCLUDE` kaynağa göre, `CONFIG_FILE`/`EMBEDTEXT`/`EMBEDBASE64`/`HASHFILE` çalışma klasörüne göre çözülür. Dış veri okuyan programı **proje kökünden** derleyin.
* `%%CONFIG_FILE` dosya yoksa derlemeyi **durdurmaz** (G-ONISLEM-4). Ardından `%%IFN anahtar >= 1` ile gelip gelmediğini sınayın ve gelmediyse `%%ERRORENDCOMP` ile durdurun.
* **✔ Kapandı (G-ONISLEM-6, S-279/S-672):** `%%PATH_ALIAS "@lib" AS "kutuphane"` yazıldıktan sonra `@lib/…` ile başlayan her yol karşılığıyla değişir; bunu `INCLUDE`, `EMBEDTEXT`, `EMBEDBASE64`, `HASHFILE`, `CONFIG_FILE`, `TEMPLATE` dosyası ve varlık kaynakları (`ASSET_*`, `COPY_DIR`, `LICENSEFILE`) kullanır. Tanımsız bir takma ad olduğu gibi kalır ve dosya bulunamaz.

{{ORNEK:60_kv_onislemci/include_baslik|baslik=INCLUDE: aynı dosyayı iki kez katmak}}

{{ORNEK:60_kv_onislemci/hashfile_embed_config|baslik=CONFIG_FILE ve EMBEDTEXT ile dış değer}}

## 17.8 Derleme anı denetimleri

| Yönerge | Davranış |
|---|---|
| `%%ASSERT_META koşul, "ileti"` | Koşul yanlışsa derleme `PREPROCESSOR_ASSERT_META_FAILED` ile durur (koşul `%%IF` kuralları ile değerlendirilir) |
| `%%PLATFORM WINDOWS` | Derleyicinin çalıştığı işletim sistemi uyuşmazsa hata verir; `PLATFORM` makrosunu kurar |
| `%%ENDCOMP` | Bu satırdan sonrasını derlemeye hiç almaz |
| `%%ERRORENDCOMP "ileti"` | Derlemeyi hata ile durdurur |
| `%%LOCK_META AD` | Makroyu kilitler; ihlal yalnız tanı listesine yazılır, derleme sürer (G-ONISLEM-5) |
| `%%WARN_META "ileti"`, `%%INFOMETA "ileti"` | İleti tanı listesine yazılır **ve terminale** `WARN: %%WARN_META: ileti` / `INFO: %%INFOMETA: ileti` olarak basılır; derleme sürer (S-285/S-672) |
| `%%DEPRECATED "eski", "yeni"` | Programda `eski` sözcüğü (bütün sözcük; metin sabiti ve yorum dışında) geçen her satır için `WARN: DEPRECATED: eski (satir n); yeni kullanin` uyarısı verilir |
| `%%EXPANDLIMIT n` | `FOR`/`FOREACH`/`REPEAT` tur sınırını `n` yapar (1…10 000 000; varsayılan 100 000); aşılırsa `PREPROCESSOR_*_ITERATION_LIMIT` (S-319/S-672) |
| `%%PROFILE ad`, `%%DESTOS ad` | `PROFILE` ve `DESTOS` makrolarını kurar |
| `%%NOZEROVARS ON` | **Yalnız yerel (native) x64 yollarında:** açıkça tipi verilmiş sayısal tek yerel değişkenin `DIM` anındaki sıfırlanması atlanır; değişken yığındaki eski değeri taşır. Dizi, metin, nesne ve ilk değerli (`= …`) bildirimler etkilenmez; yorumlayıcılar, JS ve WASM sıfırlamayı sürdürür |
| `%%SECSTACK ON` | **Yalnız yerel x64 yollarında:** her yordam çıkışında kendi yığın çerçevesindeki yerel yuvalar sıfırlanır; dönüş değeri korunur |
| `%%DUMP_META "dosya.json"` | Önişlemci sonuç özetini dosyaya yazar |

`NOZEROVARS` ve `SECSTACK` birlikte iki çağrı arasındaki artık yığın verisinin görünmesini ve sızmasını gösterir:

```
%%NOZEROVARS ON
FUNCTION Tekrar(n AS I64) AS I64
    DIM x AS I64      ' sıfırlanmaz: önceki çağrının x değerini görür
    DIM r AS I64
    r = x
    x = n
    RETURN r
END FUNCTION
DIM a AS I64
DIM b AS I64
a = Tekrar(5)
b = Tekrar(9)
PRINT b               ' yerel x64: 5 (yorumlayıcı/JS/WASM: 0); %%SECSTACK ON ile: 0
```

> Bu örnek **belirsiz davranışı** gösterir: başlangıç değerini kimse güvence etmez. `NOZEROVARS` yalnız ilk atamayı kendiniz yaptığınız sıcak yordamlarda anlamlıdır (S-672; sınama: `tests/preprocessor_effects`, `nozerovars_*` ve `secstack_*`).

{{ORNEK:60_kv_onislemci/kosul_assert_endcomp|baslik=ASSERT_META, PLATFORM ve ENDCOMP}}

## 17.9 Web, paket ve varlık yönergeleri

Bu yönergeler tarayıcı çıktısı (`uxb jsw --emit-browser`) için hazırlanmıştır. Her yönergenin etkisi çıktıda gözlenir (S-672: "görevi olmayan yönerge yoktur"). Paket, `--out-root`/`--run-id` altında `web/` klasörüne yazılır; `%%OUTDIR "klasör"` kökü `<out-root>/<klasör>` yapar:

```
web/                       (paket kökü; OUTDIR ile <out-root>/<klasör>)
  browser/index.html       sayfa kabuğu (BROWSER_ENTRY ile adı değişir)
  browser/manifest.json    iç içe manifest + preprocess_blocks / preprocess_assets
  browser/<varlıklar>      ASSET_*, COPY_DIR, JSON_BEGIN/MD_BEGIN dosyaları, data.json, STYLE_ENTRY / SCRIPT_ENTRY dosyaları
  js/output.js, js/ux_runtime.js
  wasm/output.wat          (--emit-wat ile) ve WAT_BEGIN dosyaları
  generated/<yol>          GEN_BLOCK içerikleri
  README.md, expect.txt, LICENSE   DOC, TEST_EXPECT, LICENSEFILE
```

| Grup | Yönergeler ve etkileri |
|---|---|
| HTML/CSS/JS blokları | `HTML_BEGIN`, `CSS_BEGIN`, `JS_BEGIN`, `WASM_HOST_JS_BEGIN`, `HTML_LINE`, `CSS_LINE`, `JS_LINE`, `CSS_RULE`, `CSS_IMPORT`, `HTMLIMAGE`, `HTMLAUDIO`: satırlar tarayıcı kabuğuna yazılır. `STYLE_ENTRY` / `SCRIPT_ENTRY` CSS ve kullanıcı JS'ini ayrı dosyaya alıp bağlar |
| Ham veri blokları | `JSON_BEGIN` (geçerli JSON olmalı), `JSON_ARRAY_BEGIN` + `JSON_SET` (`data.json`; `DATA_JSON` adı seçer), `MD_BEGIN` (+ `MD_SAFE`, `MD_CSS`: Markdown'dan `.html`), `WAT_BEGIN` (`wasm/` altına dosya), `WAT_FUNC_BEGIN` / `WAT_EXPORT` / `WAT_IMPORT` / `HOST_IMPORT` (WAT modülünün içine) |
| Bölüm ve şablon | `SECTION` … `ENDSECTION` (içerideki blokların varsayılan bölümü), `TEMPLATE`, `TEMPLATE_BEGIN` … `TEMPLATE_END`, `TEMPLATE_USE ad [INTO "dosya"]` (`{{ANAHTAR}}` doldurma) |
| Varlık | `ASSET_COPY/FILE/IMAGE/AUDIO` kopyalar (kaynak yoksa uyarı), `ASSET_REQUIRE` / `REQUIRE_ASSET` yoksa hata, `COPY_DIR` ağaç kopyalar, `LICENSEFILE` → `LICENSE`, `FINGERPRINT_ASSETS` adlara parmak izi ekler, `ASSET_ROOT` arama kökü, `SANDBOX_ROOT` okuma sınırı |
| Çıktı biçimi | `MINIFY JS|CSS|HTML|ALL`, `EMITNOTE` (sayfa/JS/WAT yorumu), `SOURCE_MAP` (blok önüne `src:` yorumu), `OUTDIR`, `BROWSER_ENTRY` |
| Paket ve tarayıcı bildirimi | `BUNDLE_NAME/VERSION/ID`, `AUTHOR`, `LICENSE`, `BUILD_ID` (başlık, `<meta>`, manifest, README), `CSP`, `SECURITY_NOTE`, `CAPABILITY`, `FEATURE`, `ROUTE`, `API_ENDPOINT` (sayfada `globalThis.uxb…` tabloları), `EXPORT_BASIC` (işlev ve imza denetimi + `globalThis.uxbExports`), `DOC`, `TEST_EXPECT`, `MANIFEST_SET`, `MANIFEST_REQUIRE` |
| Üretilen dosya | `GEN_BLOCK` … `GEN_END` içeriği yazar, `GEN_FILE` dosyayı bildirir (blok yoksa boş dosya + uyarı, tür `JSON` ise geçerli JSON şart) |
| Güvenlik kapıları | `ALLOW_RAW_JS`, `ALLOW_RAW_WAT`, `SAFE_PATHS`, `REQUIRE_HOST_BINDING`: ham JS/WAT ve yol kaçışı kapalı gelir |

* **✔ Kapandı (G-ONISLEM-6, G-ONISLEM-7, G-ONISLEM-12, G-ONISLEM-14, G-ONISLEM-17, G-ONISLEM-18 ve G-ONISLEM-22; S-279, S-280, S-281, S-283, S-285, S-319, S-672; kaynakta, `k1022v` ve sonrası):** Eskiden 124 yönergenin 64'ü "yalnız kayıttı" (Ek C'de `KAYIT`); hepsine gözlenebilir etki verildi ve sınama paketine bağlandı (`tests/preprocessor_effects`, 133 vaka). `KAYIT` durumu Ek C'de artık hiçbir satırda yoktur.
* `ASSET_*` kaynağı ile hedefi **virgülle** ayrılır (G-ONISLEM-7, S-281): boşlukla yazılan `"a" "b"` artık sessizce geçmez, `PREPROCESSOR_ASSET_SEPARATOR` ile reddedilir.
* `MINIFY` yalnız muhafazakâr işler yapar: yorum satırlarını, boş satırları ve baştaki boşlukları atar; CSS'te yalnız `{ } ; ,` çevresindeki boşluğu siler, `:` çevresine dokunmaz.
* `HOST_IMPORT` bağlama işlevini yazmaz: sayfa `globalThis.uxbHostImportSpec` tablosunu verir, siz `globalThis.uxbHostImports["modül.ad"]` altına işlevi koyarsınız; WASM yükleyici bunları içe aktarma nesnesi yapar. Bağlanmamış çağrı hata verir.
* `EXPORT_BASIC Ad AS "I32(I32,I32)"` ile var olmayan ya da imzası uyuşmayan işlev derlemeyi durdurur (`EXPORT_BASIC_FUNCTION_MISSING`, `EXPORT_BASIC_SIGNATURE_MISMATCH`). JS'te `globalThis.uxbExports.Ad(…)` bir **Promise** döner (üretilen işlevler `async`'tir).
* `%%FEATURE ad` yalnız manifeste yazmaz: `FEATURE_AD = 1` makrosunu da kurar, sonraki `%%IF FEATURE_AD` onu görür. Şablon kullanımı (`TEMPLATE_USE`) kaynak metni üretir; tarayıcı paketi gerekmez:

{{ORNEK:60_kv_onislemci/sablon_kullan|baslik=TEMPLATE ile kalıp, FEATURE ile özellik bayrağı}}

Güvenlik kuralları sessiz geçmez:

| İstek | Sonuç |
|---|---|
| `%%JS_BEGIN` bloğu, izin vermeden | `RAW_JS_PAYLOAD_NOT_ALLOWED_FOR_TARGET` |
| `%%TARGET WEB` + `%%JS_BEGIN "x.js" RUNTIME` | İzinli (kontrollü çalışma zamanı bloğu) |
| `%%ASSET_COPY "../x.txt", "x.txt"` | `%%ASSET_* path escape blocked by SAFE_PATHS` (kapatmak için `%%SAFE_PATHS OFF`). Kaynak ve hedef **virgülle** ayrılır; boşlukla yazılan `"a" "b"` `PREPROCESSOR_ASSET_SEPARATOR` ile reddedilir (G-ONISLEM-7) |
| `%%WAT_IMPORT "env", "bilinmeyen", ...` | `WAT_IMPORT_BINDING_MISSING` (kapatmak için `%%REQUIRE_HOST_BINDING OFF`) |
| `%%SANDBOX_ROOT "../disari"` | `PREPROCESSOR_MANIFEST_DIRECTIVE_FAILED: SANDBOX_ROOT` (`20261014_0253`'te kod `PREPROCESSOR_B_DIRECTIVE_FAILED` idi) |
| `%%EMBEDTEXT "../disari.txt" AS X` | `EMBEDTEXT source path is unsafe` |

Blok gövdesindeki `{{AD}}` makroları **açılmaz** (G-ONISLEM-16); `%%SET TITLE = "Demo"` yazıp bloğa `{{TITLE}}` koyarsanız çıktıda `{{TITLE}}` aynen kalır.
Tarayıcı kabuğu üretmenin tam kullanımı Bölüm 21'dedir.

## 17.10 Yönergeler birbirini besler

Önişlemcinin gücü, yönergelerin **çıktısını birbirine girdi** yapmaktan gelir. Aşağıdakiler hepsi çalıştırılarak doğrulanmıştır:

| Önce çalışan | Sonra kullanan | Ne elde edilir? |
|---|---|---|
| `%%FOREACH` | `%%DEFINE` | Döngünün son değeri makro olarak kalır |
| `%%FOREACH` | `%%MACRO KATLA{{N}}(X) …` | Makro **adı** üretilir (`KATLA2`, `KATLA3`) |
| `%%FOREACH` | `%%INCLUDE "gov{{N}}.uxbh"` | Dosya adı döngüyle üretilir |
| `%%FOREACH` | `%%IFN {{N}} >= 3` | Döngü değerine göre satır seçilir |
| `%%FOR` | `%%FOREACH` (ve tersi) | İç içe üretim |
| `%%CONFIG_FILE` | `%%IFN SURUM >= 3` | Ayar dosyası derlenen kodu belirler |
| `%%EMBEDTEXT` | kaynak kodu | Dosya içeriği doğrudan koda girer |
| `%%ENV` | kaynak kodu | Derleme makinesinin değeri koda girer |
| `%%HASHFILE` | `%%IFC` | Dosyanın değişip değişmediği derleme anında sınanır |
| `%%INCLUDE` | `%%DEFINE` | ✔ aynı çeviri biriminde iki yönlü makro görünürlüğü (S-632 / G-ONISLEM-19) |
| `%%DEFINE` | `%%DEFINE` / `%%MACRO` | ✖ makro içinde makro açılmaz (G-ONISLEM-9) |

Önişlemci ayrıca **dilin bütün ögelerini** üretebilir; çünkü ürettiği şey düz kaynak metnidir: `FUNCTION`, `SUB`, `TYPE`, `CLASS`, `THREAD`, `EVENT`, `SELECT CASE` kolları, dizi atamaları, `CONST` satırları. Bölüm 22'de bunun daha büyük örnekleri vardır
(örneğin `%%FOREACH` ile üretilen `THREAD`'ler, ana programda `SPAWN` ile başlatılır).

### Tasarımda olup bugün olmayan yönergeler (◇ HEDEF)

Tasarım belgelerinde geçen ama kaynağın 124 yönergelik kanonik listesinde **bulunmayan** yönergeler vardır. Bunlardan biri yazılırsa önişlemci **kapalı başarısızlıkla** durur (`META_UNKNOWN_DIRECTIVE: ADI`, çıkış 2); yani sessiz yanlış yoktur, ama özellik de yoktur:

| Yönerge ailesi | Tasarımdaki amacı | Kayıt |
|---|---|---|
| `%%DERIVE JSON, EQ, HASH FOR T`, `%%GENERATE REST_HANDLERS`, `%%GENERATE_SERIALIZER`, `%%GEN_SOURCE_BEGIN/END`, `%%GEN_FUNCTION`, `%%FUNCTION_META`, `%%FOREACH_FIELD` | Üretici (generator) kayıt defteri: kayıttan işleyici, serileştirici, eşitlik, özet işlevleri üretmek; tip alanları üzerinde dolaşmak | G-HEDEF-15 |
| `%%GEN_BLOCK SOURCE` (üretileni **derlenen kaynağa** eklemek) | Bugün `%%GEN_BLOCK` yalnız dosyaya yazar | G-HEDEF-15 |
| `%%BRIDGE_BEGIN/HOST/PORT/TRANSPORT/PROTOCOL/END` | Yerel EXE ↔ tarayıcı köprüsünü bildirmek | G-HEDEF-16 |
| `%%PATCH_BLOCK/PATCH_END/PATCH_FILE/PATCH_REPLACE/PATCH_PREPEND/PATCH_APPEND` | Üretilen dosyalara kontrollü yama | G-HEDEF-16 |
| `%%USE`, `%%POST`, `%%TEMPLATE_APPLY`, `%%TEMPLATE_PARAM`, `%%TEMPLATE_FILE`, `%%DATA_SCHEMA/IMPORT/EXPORT/FORMAT` | Şablon uygulama, sonradan işleme ve veri şeması | G-HEDEF-16 |
| `%%PYTHON_EXEC` | **Hiç konmayacaktır**: rastgele işletim sistemi komutu, tekrarlanabilirliği ve JS/WASM paketlemeyi bozar | — |

PP seçicileri ortak motor imalatında kaldırıldı; eski girişler kabul edilmez (S-321/G-ONISLEM-15). REM META hedefleri ayrı izlenir (S-136).

## 17.11 Önişlemci ile ilgili programlama kararları

* Seçilmeyen kola ihtiyaç yoksa çalışma anında `IF` yazmayın; `%%IF` ile **derleme anında** eleyin (kod küçülür, hata kolu hiç derlenmez).
* Büyüktür/küçüktür gereken her yerde `%%IFN` kullanın; `%%IF`'te yalnız eşitlik yazın.
* Makro gövdesini ve parametrelerini **parantez içine alın**: `%%MACRO KARE(X) ((X) * (X))`.
* Döngü değişkenini `{{AD}}` ile yazın; yönerge adlarıyla çakışmayan, uzun ve açık adlar seçin.
* Dış veri okuyorsanız `%%CONFIG_FILE` sonrasında beklenen anahtarın geldiğini **kendiniz sınayın**.
* Aynı kodu birden çok tip için yazmak gerekiyorsa elle kopyalamayın; `%%FOREACH` ile üretin.
* Yönerge satırına yorum yazmayın; yorumu ayrı satıra koyun.
* Üretilen metni gözle denetlemek için `--preprocessed-out` kullanın.
* Ortak motorda PP seçicisi yazmayın; ham bloklar için gereken izin ve hedefi açıkça belirtin.


### 17.16 INCLUDE makro kapsamı — 20 Ekim kök düzeltmesi

`INCLUDE` ve `%%INCLUDE` bir başlığı aynı çeviri biriminin içinde işler. Ana
kaynağın nesne makrosu başlığın koşullarında okunur; başlıkta tanımlanan makro
ana kaynağın devamında ve iç içe başlıklarda kullanılabilir. Ön tanımlı
bayraklar her başlıkta yeniden kurulmaz. İki ayrı `PreprocessRun` çağrısı
birbirinin tanımlarını devralmaz. Ortak motor bu kapsamı korur.
Kalıcı kaynak kabulleri `tests/output_isolation/` altındadır; eski dosya-başı
kopuk tablo gözlemi G-ONISLEM-19 artık tarihsel kayıttır.

21 Ekim adayı ortak PP motorunu içerir; ana sürüme geçiş ve ölçüm kapsamı sonuç raporunda belirtilir. META uzantıları ayrıca açık hedeftir.
