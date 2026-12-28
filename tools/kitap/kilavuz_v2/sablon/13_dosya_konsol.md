# 13. Dosya, konsol ve süreç işlemleri

## 13.1 Konsol: `PRINT`, `INPUT`, `CLS`, `COLOR`, `LOCATE`

| Komut | Ne yapar? | Not |
|---|---|---|
| `PRINT öğe; öğe` | Ekrana yazar; `;` bitişik, `,` sonraki 14 sütunluk bölgeye hizalar; sondaki `;` veya `,` satır sonunu bastırır | Bölüm 3; 19 Ekim kabulü aşağıda |
| `INPUT [istem,] değişken` | Klavyeden bir satır okur: `INPUT "Ad: ", ad` | Deyimdir (✔ üç motorda). `s = INPUT("istem")` işlev biçimi AST'de yoktur |
| `CLS` | Ekranı siler | ✔ |
| `COLOR ön, arka` | Yazı ve zemin rengi (0-15) | ✔ |
| `LOCATE satır, sütun` | İmleci konumlar | ✔ |
| `CSRLIN()`, `POS()` | Güncel mantıksal konsol satırını ve sütununu `I32` olarak verir | ✔ 29 Ekim, compiler31/runtime6: altı motor hedef35/35 ve sonradan eklenen inline PRINT6/6; S-716. İki değer de1’den başlar; yalnız son LOCATE kaydı değildir. Argüman almaz |
| `INKEY(flags[, state])`, `GETKEY()` | Tuş okur (beklemeden / bekleyerek) | ✔ Temel native kabul (28 Ekim, compiler21/runtime5): INKEY(0) boş kuyrukta0, gerçek tuşta kod; GETKEY gerçek kuyruğu bekleyerek tüketir. Gizli Windows konsolunda ekran/renk/imleç/CLS ve tuş etkileri iki native motorda12/12 paket içinde doğrulandı. Bütün flags/state anlamı ve diğer motorların etkileşimli kabulü henüz ölçülmedi |
| `TIMER` | Saniye cinsinden saat ölçümü | ✔ **Altı yolda aynı tanım** (G-DIL-20, S-624; kaynakta, `k1022i` ve sonrası): yerel saatle gece yarısından beri geçen saniye, kesirli `F64` (`0 <= TIMER < 86400`; milisaniye çözünürlük); iki `TIMER` farkı süreyi verir. Derleyici ile `uxb_runtime.dll` birlikte yayımlanmalıdır: `TIMER` kullanan native ve eski AST-x64 program yeni DLL ister. `20261014_0253`'te değer ve tür motorlara göre farklıydı (AST/MIR sistem açılışından beri saniye, JS 1970'ten beri, native x64'te `F64` değişkene atanınca çöp sayı, eski AST-x64'te `0`). Birimli biçimler (`TIMER("ms")`, `TIMER(başlangıç, bitiş, "s")`; birimler `ns us ms s min h day year`) ön uçta argümansız `TIMER` ve açık aritmetiğe çevrilir ve altı yolda aynı değeri verir; geçersiz birim derleme hatasıdır (✔ G-DIL-22 kapandı, S-651, `k1022n`; `20261014_0253`'te yalnız AST'de çalışırdı) |

{{ORNEK:12_ekran/cls_color_locate|baslik=CLS, COLOR, LOCATE}}

{{ORNEK:11_io/print_virgul|baslik=PRINT virgül bölgeleri}}

**19 Ekim PRINT sözleşmesi (S-180, S-251/G-WASM-2, S-342/G-JS-8).**
Kolon sayacı PRINT deyimleri arasında sürer. Virgül, mevcut sıfır tabanlı
kolondan sonraki 14'ün katına kadar boşluk yazar; kolon zaten 14 ise 14
boşluk daha yazar. Noktalı virgül boşluk eklemez. Sonda virgül hizalama
boşluklarını yazar ve satırı açık bırakır; sonda noktalı virgül de satırı
açık bırakır. Boş PRINT yeni satır yazar. Metin içindeki CR/LF kolon sayacını
sıfırlar. Sayı/metin öğeleri ve yan etkili çağrılar bir kez değerlendirilir.

**Güncel konum sözleşmesi (29 Ekim, S-716).** `CSRLIN()` satırı,
`POS()` sütunu döndürür. Başlangıç ve `CLS` sonrası `(1,1)` olur.
`LOCATE 5,7` hem konumu hem PRINT bölge sayacını değiştirir; ardından
`PRINT "Z",` sütunu15’e taşır. PRINT sonundaki satır sonu satırı artırır,
sütunu1 yapar. CR yalnız sütunu1 yapar; LF ayrıca satırı artırır.
TAB sonraki8 sütunluk durağa, BS en az1 kalacak şekilde önceki sütuna gider;
NUL konumu ilerletmez. UTF-8 devam byte’ları ayrı sütun sayılmaz;
her Unicode kod noktası bir mantıksal sütundur. Birleşen işaretlerin ve geniş
karakterlerin terminale göre görsel genişliği, dış programların hareketleri ve
terminal genişliğine bağlı otomatik sarma bu taşınabilir konumun parçası değildir.
`PRINT #` dosya çıkışı ekran konumunu değiştirmez. Sorgular çıktı üretmez.
Parantezsiz `POS`/`CSRLIN` bildirilmiş değişken adları olarak kullanılabilir;
yerleşik sorgu çağrısı parantezle yazılır. `POS(0)` bu paketin yüzeyi değildir.

```basic
PRINT "AB";
DIM sutun AS I32 = POS()       ' 3
PRINT
DIM satir AS I32 = CSRLIN()    ' 2
PRINT satir, sutun
```

`tests/print_zones` ham stdout'u karşılaştırır: boşluk, sona boşluk, boş
satır ve son satır sonunun bulunmaması korunur. Altı motorun son kabulü
`reports/nul_redim_print_20261019/SONUC.md` içindedir. Unicode ekran hücresi
genişliği ve LOCATE ile ortak kolon modeli bu ASCII kabulünün kapsamı değildir.

## 13.2 Metin dosyaları

Dosya **kanal numarası** (`#1`) ile açılır, yazılır ya da okunur, sonra kapatılır.

| Komut | Anlamı |
|---|---|
| `OPEN "ad" FOR OUTPUT AS #n` | Yazmak için aç (dosya sıfırlanır) |
| `OPEN "ad" FOR APPEND AS #n` | Sonuna eklemek için aç |
| `OPEN "ad" FOR INPUT AS #n` | Okumak için aç (dosya yoksa AST ve MIR durur; **x64 hata vermez**, G-DOSYA-5) |
| `PRINT #n, öğe` | Dosyaya bir satır yaz |
| `INPUT #n, değişken` | Dosyadan bir satır oku. (`INPUTF #n, …` yoktur: deyim kaydında bulunur ama sözcük tablosunda yoktur, işlev çağrısı sanılıp `UXB_CALL_PAREN_REQUIRED` ile reddedilir, G-DOSYA-6) |
| `EOF(n)` | Dosya sonu mu? (-1 / 0) |
| `LOF(n)` | Dosya boyutu (bayt) |
| `CLOSE #n` | Kanalı kapat |

* Kanal numarası bir değişkenle de verilebilir: `OPEN "x" FOR OUTPUT AS #f`. Numara bir `I32` değişkenden, bir `TYPE` alanından (`AS #k.no`) ya da ifadeden (`AS #(1 + 1)`) gelebilir; AST, MIR, x64 ve eski AST-x64'te ölçüldü (`20261014_0253`).
* **`FILE_HANDLE`, tipli dosya tutamacı (✔ kaynakta uygulandı, 2026-10-17; G-DOSYA-10, S-549; kılavuzun ölçüm ikilisi `20261014_0253`'te bu ad ayrıştırma hatasıyla reddedilir).** `FILE_HANDLE`, kanal numarasını tutan **adlı bir `I32`**'dir (varsayılan `0` = «açık değil»). Değişken, parametre (`BYREF` dahil), `TYPE` alanı ya da sınıf alanı olabilir; `PRINT f` numarayı yazar, sayıyla karışık kullanılır. Kural: **`#` yazarsanız numara sizindir, yazmazsanız (ve işlenen bir `FILE_HANDLE` ise) derleyici seçer.** `OPEN "a.txt" FOR OUTPUT AS #3` yalnız 3. kanalı açar (eskisi gibi); `OPEN "a.txt" FOR OUTPUT AS f` en küçük boş kanalı seçip `f`ye yazar. `f` zaten açık bir kanal tutuyorsa program `UXB_FILE_HANDLE_IN_USE` ile durur; 255 kanalın hepsi doluysa `UXB_FILE_NO_FREE_CHANNEL`. `CLOSE f` (`#` yok, `f` bir `FILE_HANDLE`) kanalı kapatır **ve `f`yi `0` yapar**; ikinci kez kapatmak zararsızdır. `PRINT #f`, `INPUT #f`, `EOF(f)` ve `LOF(f)` olduğu gibi çalışır, çünkü `f` bir sayıdır. `OPEN … AS f` ve `CLOSE f` için `f` basit bir değişken, parametre ya da alan olmalıdır; dizi öğesi (`OPEN … AS h(2)`, `CLOSE h(1)`) `UXB_FILE_HANDLE_TARGET` ile reddedilir (ifade birden çok kez değerlendirilirdi). Sözleşme: `docs/tasarim/UXB_S544_S549_S564_DECLARE_DOSYA_TUTAMACI_NULL_20261015_TR.md` Bölüm 2.
* **`FREEFILE` (✔ kaynakta uygulandı, 2026-10-17; G-DOSYA-9, S-548; ölçüm ikilisinde `unknown symbol`):** **boş olan en küçük kanal numarasını** verir (1 … 255); 255 kanalın hepsi doluysa `0`. `TIMER` gibi parantezsiz (`n = FREEFILE`) ya da `FREEFILE()` yazılır; `FREEFILE` adlı bir değişken bildirmişseniz o ad kendi anlamını korur. `AS #1` gibi **açıkça yazdığınız kanallar da dolu sayılır**; `CLOSE #n` numarayı geri verir. Örnek (dört yerel yolda ölçüldü: AST, MIR, x64 ve eski AST-x64 aynı çıktıyı verir):

```basic
DIM f AS FILE_HANDLE
DIM g AS FILE_HANDLE
DIM satir AS STRING
OPEN "a.txt" FOR OUTPUT AS f       ' f = en küçük boş kanal: 1
OPEN "b.txt" FOR OUTPUT AS g       ' g = 2
PRINT #f, "birinci"
PRINT #g, "ikinci"
CLOSE f                            ' f = 0
CLOSE g
OPEN "a.txt" FOR INPUT AS f
INPUT #f, satir
PRINT satir                        ' birinci
CLOSE f
```

**Nasıl çalışır:** iş derleyicinin ön ucunda yapılır, `OPEN`/`CLOSE` motorlara olduğu gibi gider (AST, MIR, x64 ve eski AST-x64'te aynı sonuç). Programda `FREEFILE` ya da tutamaçlı `OPEN`/`CLOSE` varsa derleyici programa küçük bir **kanal defteri** (255 bayrak ve üç yardımcı rutin) ekler ve programdaki bütün `OPEN`/`CLOSE` deyimleri onu günceller; bunlar yoksa programa dokunulmaz. Sınırlar: defter program metnini izler, çalışma anında başarısız olan bir `OPEN` (G-DOSYA-5) kanalı programın `CLOSE`una kadar dolu bırakır. JS’te `FILE_HANDLE`/`FREEFILE` tanınır, dosya deyimleri mevcut host eksikliğinde açık ret verir. **28 Ekim kaynaklarında Node/WASM gerçek dosya sağlayıcısı vardır**; önceki WASM metin-kapısı/OPEN host50 hatası güncel davranış değildir (aşağıdaki kaynak kabulü). Testler: `tests/dosya_tutamaci` (20 program, 86 kontrol).

### Node/WASM gerçek dosya sağlayıcısı — 28 Ekim kaynak kabulü

`wat --emit-wasm` çıktısının `run_wasm.js` dosyası Node ile çalıştığında işletim sistemindeki gerçek dosyaları açar. Göreli dosya yolu programın çalışma klasörüne göredir. Ayrı bir yeni CLI seçeneği gerekmez. Tarayıcıda dosya yetkisi olan gerçek host sağlayıcısı gerekir; yokluğu `UXB_WASM_FILE_PROVIDER_MISSING` ile açıkça bildirilir. JS hedefinin dosya kapsamı bu WASM değişikliğiyle tamamlanmış sayılmaz.

| İşlem | Çalışan sözleşme |
|---|---|
| `OPEN` / `CLOSE` | INPUT, OUTPUT, APPEND, BINARY, RANDOM;1..255 kanallar; mevcut FILE_HANDLE/FREEFILE defteri; CLOSE tüm açık kanalları da kapatır |
| `PRINT #` / `INPUT #` | Gerçek UTF-8 dosya byte’ları; metin içindeki NUL korunur; mevcut noktalama ve satır sonu anlamı; INPUT bir satırı metin olarak getirir |
| `EOF` / `LOF` / `SEEK` | Dosyanın gerçek boyutu/sonu ve1’den başlayan konum; RANDOM konumu kayıt numarasıdır |
| `GET` / `PUT` | Kanonik I32 ikili aktarımı;1/2/4 byte, küçük uçlu; RANDOM’da aktarım genişliği kayıt uzunluğuna uyar, varsayılan kayıt4 byte |
| Bitiş ve hata | Normal bitiş, END ve THROW sırasında Node runner açık gerçek dosya tanıtıcılarını kapatır; asıl program hatasını korur |

Ölçülmüş kaynaklar `tests/wasm_file_provider/`: compiler23 Node8/8; yalnız stdout değil üretilen dosyaların tam byte’ları da denetlenir. `binary_seek.uxb` sonucu7/255/4660/-123456/-1, dosyası `ff3412c01dfeff`’tir. Browser yetenek reddi ve gerçek descriptor kapanışı ayrı testlerdir; bu kabul genel S-030 worker/nesne ömrü kapanışı değildir. AST/MIR’in yeni binary problarındaki eski düşüşleri S-304’te açık kalır.

* **Kaynakta düzeltilen iki dosya kusuru (2026-10-17):** MIR yorumlayıcısı bir rutinde açılan kanalı rutin dönünce kaybediyordu (`file channel not open: 1`, G-DOSYA-11, S-621); AST `OPEN`da dosya adını yalnız metin sabiti kabul ediyordu (`exec: string literal expected`, G-DOSYA-12, S-622). İkisi de ölçüm ikilisinde hâlâ vardır.
* **Dosyadan okunan her şey metindir**; sayı gerekiyorsa `CINT(VAL(satir))` ile çevrilir (bkz. örnek).
* Kapatılmamış bir dosya program bitince sessizce bırakılır; `CLOSE` her zaman yazın.

{{ORNEK:11_io/dosya_yaz_oku|baslik=Yazıp okumak}}

{{ORNEK:11_io/eof_lof|baslik=EOF ve LOF}}

{{ORNEK:51_kv_dosya/dosya_toplam|baslik=Orta düzey: sayıları dosyaya yazıp okuyarak toplamak}}

### Dosya işleminde bilinen sınırlar

| Sınır | Açıklama |
|---|---|
| ✖ G-DOSYA-1 | `INPUT #n, sayiDegiskeni`: AST yalnız tamsayı okur (`F64` değişkende `2.5` → `2`), x64'te sayı değişkenine okuma bozuktur. **Metin okuyup `VAL` ile çevirin** |
| ✖ G-DOSYA-2 | Tarihsel ölçümde ikili dosya MIR/native’de eksiktir; S-304 açıktır.28 Ekim Node/WASM I32 ikili aktarımı gerçek byte’larla çalışır (yukarıdaki kabul); bu, bütün motorların ikili eşliği değildir |
| ✖ G-DOSYA-3 | Kanalsız `CLOSE`: AST kabul eder, MIR `CLOSE channel required` der, x64 derlemez |
| ✖ G-DOSYA-4 | Yoktur: `LINE INPUT`, `KILL`, `MKDIR`, `NAME`, `DIR`, `WRITE #` (`FREEFILE` kaynakta eklendi, G-DOSYA-9) |
| ✖ G-DOSYA-5 | **Olmayan dosya:** `OPEN … FOR INPUT` AST'de FreeBASIC'in ham iletisiyle (`Aborting due to runtime error 2 (file not found)`, çıkış 2) ve MIR'de `file open failed … err=2` (13) ile durur; **x64 hiçbir hata vermeden devam eder** (`EOF` `-1` döner). Olmayan klasöre `OPEN … FOR OUTPUT` de x64'te sessizce yutulur. Dosyanın varlığını `OPEN`'dan **önce** `uxfs.FileExists` ile denetleyin |
| ✖ G-DOSYA-14 | **Kanal numarası aralığı (1 … 255) motora göre değişir:** `OPEN … AS #256`, `#0`, `#-1` AST'de «OPEN failed (7001) bad channel» ile durur; MIR, x64 ve eski AST-x64 hiçbir hata vermez, dosya açılmaz ve sonraki `PRINT #256` sessizce yutulur (S-625). Numarayı `FREEFILE`/`FILE_HANDLE` ile alın |
| ✔ G-DOSYA-13 | **255 kanalın hepsi açıkken MIR artık bozulmaz** (S-623; kaynakta, `k1022i` ve sonrası): program bittiğinde açık kullanıcı kanalları, yorumlayıcının kendi günlük ve rapor yazıcılarından önce kapatılır; başarılı program 0 koduyla, hatalı program kendi iletisiyle biter. `20261014_0253`'te kullanıcı kanalları yorumlayıcının kendi dosya numaralarını tüketir, başarılı bir program bile `UXB_DIAGNOSTIC_LOG_WRITE_FAILED` ve çıkış 22 ile biterdi |

Dosya silme, dizin oluşturma, dosya arama gibi işler için `uxfs` ve `uxpath` kütüphanelerini ya da `SHELL`'i kullanın (Bölüm 20).

## 13.3 Dış komut: `SHELL`

`SHELL "komut"` bir işletim sistemi komutu çalıştırır. İsteğe bağlı sözcüklerle çıktı ve çıkış kodu yakalanır:

| Seçenek | Anlamı |
|---|---|
| `OUTVAR değişken` | Standart çıktıyı metin değişkenine alır (sonunda satır sonu karakterleri bulunur) |
| `ERRVAR değişken` | Hata çıktısını alır |
| `CODEVAR değişken` | Çıkış kodunu alır |
| `TIMEOUT ms` | En çok bekleme süresi (milisaniye) |
| `RUNPATH`, `OUTPATH`, `ERRPATH` | Çalışma klasörü ve çıktı dosya yolları |

{{ORNEK:14_shell/shell|baslik=SHELL ve OUTVAR}}

{{ORNEK:51_kv_dosya/shell_cikti|baslik=Çıktı ve çıkış kodunu almak}}

> **Güvenlik:** `SHELL`'e kullanıcıdan gelen metni doğrudan vermeyin. Komut enjeksiyonu (kullanıcının ek komut sokması) en sık yapılan hatalardan biridir.

## 13.4 Benzerlerinden farkı

| İkili | Fark |
|---|---|
| `PRINT` ve `PRINT #n` | Ekrana / kanal `n`'deki dosyaya |
| `FOR OUTPUT` ve `FOR APPEND` | Dosyayı sıfırlar / sonuna ekler |
| `EOF` ve `LOF` | Sona geldik mi? / dosya kaç bayt? |
| `OUTVAR` ve `CODEVAR` | Komutun yazdığı metin / komutun çıkış kodu |
| `SHELL` ve `CALL(DLL, ...)` | Ayrı bir süreç çalıştırır / aynı süreçte kütüphane işlevi çağırır (Bölüm 16) |

## 13.5 Dosya, konsol ve süreç işlemleriyle ilgili programlama kararları

* **Her `OPEN` için bir `CLOSE #n` yazın**; kanal numarasını bir değişkenle de verebilirsiniz. Kanalsız `CLOSE` yazmayın (G-DOSYA-3).
* Yazma kipini amaca göre seçin: `FOR OUTPUT` dosyayı sıfırlar (rapor, çıktı), `FOR APPEND` sonuna ekler (günlük). Okuyacağınız dosyanın var olduğundan **önceden** emin olun (`uxfs.FileExists`): `OPEN ... FOR INPUT` dosya yoksa AST ve MIR durur ama x64 sessizce devam eder (G-DOSYA-5).
* **Dosyadan sayıyı doğrudan sayı değişkenine okumayın** (G-DOSYA-1). Satırı `STRING` değişkene alın, `VAL` ve `CINT`/`CDBL` ile çevirin.
* Node/WASM’da yukarıdaki I32 ikili sözleşmesi çalışır; diğer motorlardaki kalan ikili farklar S-304/G-DOSYA-2’de izlenir. Dosya silme/dizin/arama için ilgili kütüphane sağlayıcısı ayrıca gerekir (G-DOSYA-4).
* **`SHELL`'e kullanıcıdan gelen metni vermeyin** (komut enjeksiyonu). Çıktıyı `OUTVAR`, hatayı `ERRVAR`, çıkış kodunu `CODEVAR` ile alın ve **çıkış kodunu denetleyin**; uzun sürebilecek komutlara `TIMEOUT` verin.
* JS dosya G/Ç ve SHELL kapsamı G-JS-7’de ayrıdır; Node/WASM dosya kabulü yukarıdadır. Tarayıcı ortamında dosya sağlayıcısı/izinleri olmadan dosya işlemi çalışmış sayılmaz.
* Konsol çıktısını hizalamak için `PRINT a, b` sonraki 14 sütunluk bölgeyi kullanır (13.1). Eski JS ret ve WASM ayrı satır kusurları G-JS-8/G-WASM-2 kayıtlarında tarihçe olarak korunur; son ikili kabulü rapora bağlıdır.
* `INPUT` deyim biçimiyle yazılır (`INPUT "Ad: ", ad`). Otomatik testte girdi `.stdin.txt` fixture dosyasıyla verilir; tuş/ekran testi gerçek gizli konsol ve açık süreç süresi kullanır. Girdisiz etkileşimli program testte bekleyebilir.
* Süre ölçmek için `TIMER` kullanın; ölçümü iki `TIMER` farkı olarak alın, tek değeri anlamlı saymayın.
