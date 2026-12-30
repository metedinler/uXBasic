# S-758 karar önerisi — 2026-12-30

Bu belge, Mete'nin onayladığı S-758 kararının uygulama kaydıdır;
`SORUN_TAKIP.md` değiştirilmemiştir.

## Sonuç

SORUN_TAKIP'teki 19 adın tümü kullanıcıya açık, belgelenmiş veya kanıtlanmış
dil yüzeyidir. Bu nedenle **METADATA_ONLY** ya da sessizce yok sayma uygun
değildir. Her biri registry'de `ACTIVE` olarak görünmeli; hedef motorun henüz
uygulamadığı bir alt yol varsa bu, yüzeyin durumunu değil backend kapısını
`FAIL_CLOSE` olarak gösteren ayrı motor matrisiyle kaydedilmelidir.

| Yüzey | Karar | Kanıt / gerekçe |
|---|---|---|
| ANDALSO, ORELSE | ACTIVE | Kısa devre sözleşmesi, parser/semantic/interpreter yolları ve anahtar kapsam testleri |
| DATA, READ, RESTORE | ACTIVE | parser statement handlers ve R2 DATA/READ/RESTORE paketi |
| CONTINUE | ACTIVE | parser control-flow ve mevcut dil yüzeyi |
| I | ACTIVE | OPEN dosya kipinin `I` kısaltması (`INPUT` ile aynı yol) |
| INF, NAN | ACTIVE | P1/R2 IEEE özel değer sözleşmesi, parser ve tip testleri |
| CODEVAR, ERRPATH, ERRVAR, OUTPATH, OUTVAR, RUNPATH | ACTIVE | SHELL seçenek sözleşmesi, S-829 dört motor köprüsü |
| LIBTYPE | ACTIVE | LIBTYPE parser/semantic layout ve kütüphane tipi sözleşmesi |
| SPAWN, TASKGROUP, TIMEOUT | ACTIVE | görev/kabuk tasarımı ve S-030/S-830 kanıtları |

## Uygulama sınırı

1. Registry'de `Known`, `Group` ve `Kind` tablolarındaki eksik satırlar
   kanonik kategorileriyle tamamlanmalı; mevcut satırlar silinmemeli.
2. `ANDALSO`/`ORELSE`, `AND`/`OR` kararını bozmaz: kısa devre mantıksal
   işleçlerdir; bit işlemleri `&`, `|`, `^`, `~` olarak kalır.
3. SHELL seçenekleri bağımsız deyim gibi değil, `SHELL` alt yüzeyi olarak
   kaydedilmeli; `I` de `OPEN ... FOR I` kip alias'ı olarak belgelenmelidir.
4. `full_surface_coverage` ve lifecycle kapıları sabit parser dosya listesi
   yerine `src/parser/parser/*.fbs` kapsamını taramalı; fakat bu tarama,
   yüzeyin gerçek backend uygulaması yerine geçmemelidir.
5. Her satır için mevcut olumlu/olumsuz kanıt ve dört motor matrisi
   eşleştirilmeden S-758 `YAPILDI` ilan edilmemeli.

Manifest koşusunda görülen 11 `PARALLEL`/`THREAT`/`SIHIRLIMETOT` bulgusu
S-758 yüzeyi değildir; retired-spelling denetiminin kendi test/araç kaynakları
üzerindeki bulgusudur ve ayrı ele alınmalıdır.

## Uygulama ara kanıtı

Kararın registry kısmı uygulandı: 19 adın eksik `Group/Kind`
eşlemeleri eklendi (`ANDALSO/ORELSE`, DATA/READ/RESTORE, SHELL seçenekleri,
`I`, INF/NAN, LIBTYPE ve SPAWN dahil). `tests/r2_surface_registry/run_tests.ps1`
sonucu **4/4 PASS**. Ardından `build_64.ps1 -Force` FreeBASIC derlemesi
`exit=0` ile tamamlandı ve güncel çıktı `bin/uxb.exe` oldu.

Güncel dört motor ölçümü:

- `s553_nan_inf.uxb`: MIR/x64/JS/WASM **4/4 geçti**.
- `s550_data_read_restore.uxb`: MIR/x64/JS/WASM **4/4 geçti**.
- `s829_shell_degiskenleri.uxb`: MIR/x64/JS/WASM **4/4 geçti**.

Raporlar `reports/test_arayuzu/20261230_004631_4539a2ba5f.json`,
`20261230_004720_f9a9ed3a61.json` ve
`20261230_004759_63295970df9.json` altında tutulur. Bunlar S-758'in tüm 19
satırını kapatmaz; tam lifecycle/coverage matrisi ve eksik yüzeylerin
olumlu-olumsuz testleri tamamlanmadan S-758 kapanmış ilan edilmeyecektir.

Lifecycle aracı da düzeltildi: parser kapsamı artık sabit altı dosya yerine
`src/parser/parser/*.fbs` tarıyor. Güncel koşuda **31 parser kaynağı**, 450
yüzey ve **14 gerçek/inceleme bekleyen eksik rota** raporlandı. Gate'in FAIL
vermesi korunmuştur; bu eksikleri yalnızca registry satırıyla PASS'a çevirmedim.
Manifest oluşturucu yolu da aktif `tool_py/tools/Stools` yerleşimine düzeltildi.

Resmi `kv_kapanis` koşucusu ile S-758'e bağlı mevcut alt matris de ölçüldü:
`s553_nan_inf`, `s550_data_read_restore`, `s829_shell_degiskenleri` toplamı
**12/12 PASS**; anahtar kapsamdan `ak_andalso_01`, `ak_orelse_01`, `ak_inf_01`,
`ak_nan_01`, `ak_restore_01`, `ak_timeout_01` toplamı **22/22 PASS** (timeout
fixture'ının motor filtresi nedeniyle 22 beklenen koşu). Bu ölçümler olumlu
kanıttır; lifecycle'daki 14 eksik rota için olumsuz/fail-close kanıtı ve tam
19-yüzey matrisi hâlâ gereklidir.
