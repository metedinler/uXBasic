# Codex çalışma hedefi — Claude toplu iş planı 2026-12-29

Bu kayıt, Mete'nin `/GOAL` talebini aktif çalışma hedefi olarak sabitler.

## Amaç

R2 v5 tasarımını canlı `uxb/` compiler kaynağında tamamlamak; G0–G16 planındaki
açık S-kayıtlarını, R1/R2 ve birleşik sözleşme belgelerindeki eksikleri, pozitif
ve negatif testlerle kapatmak. Son kabul; MIR, native x64, JS ve WASM gerçek
yürütmelerinin beklenen sonuçlarda geçmesi, tanıların doğru reddetmesi ve CLI,
önişlemci, builtin, operatör, veri tipi/yapısı, kütüphane ve dokümantasyon
yüzeylerinin güncel olmasıdır.

## Çalışma düzeni

- Claude ile dosya katmanı sahipliğine göre çakışmasız çalışılır.
- Codex alanı: G4 JS (`src/codegen/js/*`, `runtime/js/*`, `runtime/browser/*`),
  G7 önişlemci (`src/preprocessor/*`), G8 CLI/tanı (`src/cli/*` ve tanı/rapor
  JSON yazıcıları). Ortak dosya için önce claim açılır.
- Claude alanına ve AST/eski AST-x64 dondurulmuş kusurlarına izinsiz kod
  yazılmaz.
- Her kayıt için pozitif/negatif test, dört motor ölçümü, kök neden, kanıt ve
  durum kaydı tutulur. Test gevşetilmez.
- Kaynak/testler yalnız `uxb/` altında; Codex testleri `tests/kv_codex/` altında;
  geçici karalamalar Claude ortak scratchpad'ında tutulur.
- Python, FreeBASIC, NASM, GCC/G++, Node, wat2wasm, Lua ve SWI-Prolog yolları
  `config/uxb_araclar.json` üzerinden çözülür; sabit yeni yol yazılmaz.
- Her grup sonunda `kv_kapanis` ve `anahtar_kapsam` ölçümü, rapor ve yedek
  alınır. Üretim çıktıları Claude adaylarını ezmeden `codex_*` adıyla ayrılır.

## Sıra

G0–G2 tabanı izlenir; Codex sahipliğinde G4 (S-215, S-245, S-408, S-436,
S-249, S-432, S-341, S-343, S-363, S-289), sonra G7, sonra G8 yürütülür.
G16 belge/araç güncellemeleri her grupla birlikte yapılır.

## Araç doğrulaması 2026-12-29

Python 3.12.10, FreeBASIC 1.10.1, NASM 2.16.01, GCC/G++ 14.2.0, Node
24.13.0, wat2wasm 1.0.41, Lua 5.4.6 ve SWI-Prolog 10.0.2 bulundu.
Güncel arayüz `tools/test_arayuzu/uxb_test_arayuzu.py`; arayüz birim testleri
geçti. S-215 gerçek koşusu MIR/JS/WASM'da çalıştı; x64 için import library
eksikliği ayrıca takip ediliyor.

## Durum

G4/S-215, S-245/S-408, S-436, S-249 ve S-432 JS ölçümleri kayda alındı;
S-363 browser DOM sink düzeltmesi uygulanıp ayrı adayla doğrulandı. S-341'de
RANDOMIZE JS codegen açığı düzeltildi ve üç motorla ölçüldü; kayıt çoklu yüzey
olduğu için bütünü kapanmadı. S-289 UTF-8 byte string parity düzeltmesi
uygulanıp MIR/JS/WASM üçlüsünde `7,7,2,2,231` ile doğrulandı. S-343 VARPTR
tanı iyileştirmesi kaynakta hazır, fakat son aday build Claude'un semantic
dosyasındaki yinelenen tanım nedeniyle bekliyor. S-432 WASM DICT-get parity
kalanı Claude'a devredildi; hedef aktif kalır.

G7/S-274 için `%%IF`/`%%ASSERT_META` boolean ve karşılaştırma kapısı kaynakta
güncellendi; S-275 için `%%I` ile `%%IF` çakışması tam yer tutucu sınırıyla
düzeltildi. Her ikisinin pozitif/negatif fixture'ları eklendi. Eski adayla
S-275 WASM kırılması `$1F` yerel değişken kanıtıyla yeniden üretildi; yeni
binary ölçümü aynı Claude semantic derleme engeli kalkınca yapılacak.

G7/S-276 için koşul yönergesi yığını sertleştirildi: sahipsiz/çift `%%ELSE`,
sahipsiz `%%ENDIF` ve eksik kapanış artık açık preprocessor hatasıdır. İki
negatif fixture eklendi; bu değişiklik sonrası build, Claude-owned
`mir_lower_stmt_core_split.fbs` içindeki eksik `MIRWriteQuotedExpr` sembolü
nedeniyle FBC exit 1 ile beklemede.

G7/S-277 için `%%CONFIG_FILE` okunamayan dosyada artık derlemeyi durduran açık
`PREPROCESSOR_CONFIG_FILE_NOT_FOUND` tanısı üretiyor. Eksik dosya testi dört
motorda rc=2 ile geçti; mevcut config pozitif yolu aday compiler ile
`s277-config-ok` verdi.

G7/S-278 için `%%DEFINE`/`%%SET` kilit ihlali artık derlemeyi kesiyor; iki
negatif fixture MIR/x64/JS/WASM'da rc=2 ile geçti. S-282 apostrof yorum yaması
kaynakta hazır, fakat WASM kaynak/gömülü eşleşme kapısı çözülmeden binary
doğrulaması yapılamıyor.

S-284 mevcut adayla web paketinde doğrulandı: `%%FOR` içindeki HTML bloklarında
`{{AD}}` sırasıyla `1` ve `2` olarak açıldı; üretilen HTML'de yer tutucu kalmadı.

G8/S-452 için CLI kaynak yolu doğrulaması dosya varlığını uzantıdan önce
denetleyecek şekilde güncellendi; eksik `.uxb` yolu artık açık `Source file not
found` tanısı hedefliyor. CLI regresyon testine negatif vaka eklendi, binary
doğrulaması WASM kaynak/gömülü eşleşme kapısı kalkınca yapılacak.

Eski aday CLI regresyonunda 72/73 test geçti; tek kalan yeni S-452 vakası
`Kaynak dosya okunamadi` iletisinde kaldı. Kaynak yaması bunu açık
`Source file not found` tanısına dönüştürmeyi hedefliyor.

Yeni aday `bin/uxb_codex_g7_s274_s452.exe` ile S-282 pozitif/negatif testleri
MIR/x64/JS/WASM'da geçti. S-452 CLI regresyonu 73/73 geçti ve yeni eksik
kaynak vakası açık dosya-bulunamadı tanısıyla doğrulandı.

S-456 için `UXBErr45Infer` motor etiketini alt dizeyle değil sözcük
sınırıyla eşleştirecek şekilde düzeltildi. `cast` içindeki `ast` artık AST
olarak sınıflandırılmıyor. `s456_ast_word_boundary_negative.uxb` MIR/x64/JS/WASM
ile çalıştırıldığında dört motor da aynı beklenen explicit-cast semantic
hatasını verdi; CLI regresyonu 73/73 geçti. G7/G8 tamamlanmış değildir; kalan
kayıtlar ve diğer gruplar açık kalır.

S-286 mevcut davranışla dört motorda yeniden ölçüldü: bilinmeyen `REM %%ATTR`
ve `REM %%MIR` satırları yorum olarak kalıyor ve program `9` üretiyor.
S-367 için nesne makro değerlerinin transitif açılımı eklendi. Pozitif fixture
MIR/x64/JS/WASM'da `7`, negatif fixture bilinmeyen sembol tanısı ile geçti;
CLI regresyonu 73/73. G7/G8 ve toplu hedef hâlâ tamamlanmış değildir.

S-369 için `%%EVAL` integer aritmetik değerlendiricisi eklendi; `+`, `-`, `*`,
`/`, makro atomları ve öncelik destekleniyor. Pozitif test dört motorda
`42,14,7,4` verdi; sıfıra bölme negatif testi dört motorda rc=1 ile kapandı.
G7 ve toplu hedef hâlâ açık; kalan kayıtlar çalışılmaya devam ediyor.

S-370 için `%%FOREACH` CSV ayırımı tırnak farkındalıklı yapıldı. Tek tırnaklı
`"a,b"` öğesi dört motorda aynı `a,b` çıktısını verdi; sahipsiz `%%NEXTMETA`
negatif testi dört motorda aynı rc=2 tanısını verdi. S-670 karma döngü
fixture'ındaki bağımsız `IF_WITHOUT_ENDIF` uyumsuzluğu açık kaldı.

S-406 için deklaratif köprü kontratı eklendi: BRIDGE_BEGIN/HOST/PORT/
TRANSPORT/PROTOCOL/END alanları doğrulanıyor ve manifest’e yazılıyor. Geçerli
fixture dört motorda `406`, eksik alanlı fixture dört motorda aynı rc=2 tanısı
verdi. Gerçek socket/browser transport runtime katmanı hâlâ açık.

G8/S-462 için program-output ve final-screen seçenekleri runtime çalıştırmayan
fiillerde artık açıkça reddediliyor. Yeni CLI negatif testi dahil regresyon
74/74 geçti. S-405, S-406 transport runtime ve toplu planın kalan kayıtları
hâlâ açık.

### G7/S-370 — 2026-12-29

Turn-by-turn `FOREACH` (BREAK/CONTINUE) yolu da tırnaklı virgülleri koruyor.
Pozitif/negatif arayüz testleri dört motorda geçti; `a,b` ve ortak rc=2
tanısı doğrulandı.

### Tanı yeniden ölçümü — S-193 / S-500

S-193 tanı sözleşmesi paketi `26/26`, S-500 provider tanı tutarlılığı `3/3`
geçti. Bu ölçümler mevcut kısmi uygulamayı doğrular; S-193/S-500 tasarım
kapsamının tüm açık kayıtları kapanmış sayılmadı.

### G8/S-633 — 2026-12-29

Native x64 build batch ve linker rsp birincil nesne yolları artifact klasörüne
göreli çalışacak şekilde düzeltildi. Türkçe `--out-root` altında NASM objesi
ve EXE üretildi; ASCII gerileme yolu da geçti. Dört motor program testi 4/4,
CLI regresyonu 74/74; erişilemeyen kök açık hata verdi.

### G8/S-447 — 2026-12-29

Symbol/type JSON üretimi gerçek semantic kaynaklara bağlandı: symbol JSON
gerçek symbol table kayıtlarını, type JSON Step5 type facts alanlarını taşıyor.
Pozitif ve negatif fixture dört motorda tamamlandı; CLI regresyonu 74/74 geçti.
G8 ve G0–G16 toplu hedefi açık kalıyor.

### G7/S-405 — 2026-12-29

`%%GEN_BLOCK SOURCE [generator] ... %%GEN_END` gövdesi artık generated source
origin ile derlenen uXBasic kaynak akışına enjekte ediliyor; `generated.txt`
artefaktına düşmüyor. Pozitif fixture dört motorda `405` ile rc=0, eksik
`GEN_END` negatif fixture dört motorda ortak `META_BLOCK_END_MISSING` ile rc=2
verdi. Bu, S-405'in SOURCE enjeksiyon dilimidir; tam generator registry ve
diğer generator türleri açıktır.

### G8/S-477 — 2026-12-29 (uygulama başlatıldı)

`--emit-wasm` için `--wasm-out` zorunluluğu CLI kapısına eklendi; eksik çıktı
yolu artık sessiz rc=0 yerine `CLI_WASM_OUT_REQUIRED` ile açıkça reddedilecek.
Derleme ve dört-motor/CLI ölçümü bu değişiklikten sonra alınacaktır.

### G8/S-477 — 2026-12-29

Ölçüm tamamlandı: eksik `--wasm-out` rc=20 ve `CLI_WASM_OUT_REQUIRED` ile
reddedildi; açık `--wasm-out` pozitif yolu rc=0 ile `.wasm` ve `run_wasm.js`
üretti. Tekrarlanabilir koşucu `tests/cli_flags/run_s477_wasm_out_tests.ps1`
ve kanıt `ai_koordinasyon/CODEX_G8_S477_20261229.md` olarak kaydedildi.

### G8/S-457 — 2026-12-29

`--diag-format json` terminal tanıları tek `uxb.diagnostics.v1` belgesinde
birleştirildi; katalog/dil normalizasyonu korundu. Tanı sözleşmesi paketi
`26 PASS / 0 FAIL` verdi. Kanıt `ai_koordinasyon/CODEX_G8_S457_20261229.md`
ve `reports/s457_diagnostic_contract_final2.json`.

### G8/S-458 — 2026-12-29 ölçümü

Canlı stdout/stderr ölçümünde başarılı program çıktısı yalnız stdout’ta,
derleyici iletileri stderr’de; parser hatasında stdout boş ve hata/INFO
stderr’de kaldı. Kanıt `ai_koordinasyon/CODEX_G8_S458_20261229.md`.

### G8/S-463 — 2026-12-29 tamamlandı

`par` rotasında özel parser JSON, error summary ve active-bind TXT yolları
artık gerçekten yazılıyor; doğrudan `x64 --x64-mode AST` ve `bld
--x64-mode AST` özel AST raporları da oluşuyor. `bld` raporu
`reports/s463_ast_probe3/astreport.json` içinde `X64_AST/PASS` olarak
doğrulandı. Kaynak düzeltmesi AST build dalında explicit rapor yazımını
tamamlıyor.
Kanıt `ai_koordinasyon/CODEX_G8_S463_20261229.md`.

### G7/S-670 — 2026-12-29 tamamlandı

Claude koordinasyonundaki `s670_dongu_kontrol_if_icinde` gerilemesi giderildi.
`%%BREAK`/`%%CONTINUE` artık açık `%%IFN ... %%ENDIF` koşul çerçevesini
kapatmadan recursive turu kesmiyor. Tam kayıt parse edildi ve test arayüzünde
MIR, x64, JS, WASM dört motorunun tamamı aynı çıktı ile geçti.
Kanıt `ai_koordinasyon/CODEX_G7_S670_20261229.md` ve
`reports/test_arayuzu/20261229_130542_9d78dd9528.json`.

### G7/S-406 — 2026-12-29 köprü alt işi

READY `BRIDGE_BEGIN/HOST/PORT/TRANSPORT/PROTOCOL/END` bildirimi artık standart
browser HTML shell'inde canlı `fetch` bridge bootstrap'i oluşturuyor. Pozitif ve
negatif fixture'lar MIR/x64/JS/WASM dört motorunda geçti; S-406 kaydındaki
PATCH/USE/TEMPLATE/DATA yönerge ailesi açık bırakıldı.
Kanıt `ai_koordinasyon/CODEX_G7_S406_20261229.md`.

### G7/S-406 — 2026-12-29 USE alt işi

`%%USE`, mevcut güvenli `TEMPLATE_USE` genişletme yoluna alias olarak bağlandı.
Pozitif ve negatif fixture'lar MIR/x64/JS/WASM dört motorunda geçti. Pozitif
çıktı `406` ve `407`; negatifte eksik şablon fail-closed reddedildi. Kanıt
`ai_koordinasyon/CODEX_G7_S406_USE_20261229.md`.

### G7/S-406 — 2026-12-29 TEMPLATE_FILE alt işi

`%%TEMPLATE_FILE name "file"` güvenli dosya tabanlı template okuyucusuna
bağlandı ve `%%USE` ile dört motor üzerinde doğrulandı. Pozitif çıktı `408`,
güvensiz `../` yolu negatif testte dört motorda reddedildi. Kanıt
`ai_koordinasyon/CODEX_G7_S406_TEMPLATE_FILE_20261229.md`.

### G7/S-406 — 2026-12-29 TEMPLATE_PARAM alt işi

`%%TEMPLATE_PARAM name key = value` uygulandı; pozitif `409` ve eksik şablon
negatifi MIR/x64/JS/WASM dört motorunda doğrulandı. Kanıt
`ai_koordinasyon/CODEX_G7_S406_TEMPLATE_PARAM_20261229.md`.

### G7/S-406 — 2026-12-29 TEMPLATE_APPLY alt işi

`%%TEMPLATE_APPLY name TO "file"` gerçek `GEN` artifact üretimine bağlandı.
Pozitif/negatif dört motor testleri ve gerçek web artifact yazımı geçti. Kanıt
`ai_koordinasyon/CODEX_G7_S406_TEMPLATE_APPLY_20261229.md`.

### G7/S-406 — 2026-12-29 POST alt işi

`%%POST command [args]` AST-sonrası ilan edilmiş iş emri olarak uygulandı;
AST'yi gizlice değiştirmiyor. Dört motor pozitif/negatif testleri ve browser
manifestindeki `phase=AST`/komut kaydı doğrulandı. Kanıt
`ai_koordinasyon/CODEX_G7_S406_POST_20261229.md`.

### G7/S-406 — 2026-12-29 DATA alt işi

`DATA_SCHEMA/FORMAT/IMPORT/EXPORT` güvenli manifest/asset sözleşmesine bağlandı;
pozitif/negatif dört motor testleri ve browser manifesti/asset kopyaları
doğrulandı. Kanıt `ai_koordinasyon/CODEX_G7_S406_DATA_20261229.md`.

### G8/S-470 — 2026-12-29 tamamlandı

İki karakterli göreli `--out-root` oluşturma kusuru düzeltildi. Dört motor
pozitif testi, özel CLI kökü ve mevcut-dosya negatif testi doğrulandı. Kanıt
`ai_koordinasyon/CODEX_G8_S470_20261229.md`.

### G8/S-453 — 2026-12-29 tamamlandı

Browser dışı JS/WAT/WASM hedeflerinde açık `--manifest-out` artık şema/durum/
hedef alanlı gerçek manifest yazıyor; pozitif ve yazılamayan hedef negatifleri
ölçüldü. Kanıt `ai_koordinasyon/CODEX_G8_S453_20261229.md`.

### G8/S-454 — 2026-12-29 tamamlandı

`--backend-report-json-out` ve ayrı `--backend-matrix-json-out` artık iki
dosyada da `uxb.backend_result.v1` şemalı tek-çalıştırma sonucunu yazıyor.
MIR/x64/JS/WASM 4/4 geçti; mevcut dizin negatifinde açık yazma hatası ölçüldü.
Kanıt `ai_koordinasyon/CODEX_G8_S454_20261229.md`.

### G8/S-468 — kısmi doğrulandı, devam ediyor (2026-12-29)

JSON artifact standardizasyonu ve alias yolları için merkezi yama yazıldı.
Önceki adayda status envelope ve 4/4 motor kanıtı vardı; son ortak artifact
başlığı da derlenip AST/parser ve negatif yazma testiyle doğrulandı. Tarihsel
alias kümesinin ana raporları ve run program-output/final-screen yolları da
doğrulandı; dört motor güncel adayda 4/4 geçti. Kalan 24 seçenek listesinin
tamamı tek tek ölçülmediği için kayıt henüz kapanmadı. Kanıt:
`ai_koordinasyon/CODEX_G8_S468_20261229.md`.

### G8/S-471 — 2026-12-29 tamamlandı (alias yolları)

Belgelenmiş alias seçenekleri farklı yollarla birlikte verildiğinde ikinci
yolun yok sayılması kaldırıldı; token ve AST çiftleri ayrı dosyalarla,
negatif yol hatasıyla ve dört motor 4/4 ile doğrulandı. Kanıt:
`ai_koordinasyon/CODEX_G8_S471_20261229.md`.

### G8/S-462/S-463/S-464 — güncel doğrulama (2026-12-29)

S-462 sahte program-output/final-screen raporlarını çalıştırmayan rotada
`RC=20` ile reddediyor; S-463 dört istenen raporu yazıyor; S-464 kapı testi
3/3 PASS. Kanıt `ai_koordinasyon/CODEX_G8_S462_S463_S464_20261229.md`.

### G8/S-477 — 2026-12-29 doğrulandı

`wat --emit-wasm` için `--wasm-out` eksikliği artık açık
`CLI_WASM_OUT_REQUIRED`, `RC=20` reddi veriyor. Kanıt:
`ai_koordinasyon/CODEX_G8_S477_20261229.md`.

### G8/S-465 — `--emit-nasm` alt kusuru, 2026-12-29

Ambiguous `--emit-nasm` artık sonraki argümanı tüketmeden açıkça reddediliyor;
kanonik x64 seçenekleri korunuyor. Negatif ve dört motor kanıtı:
`ai_koordinasyon/CODEX_G8_S465_EMIT_NASM_20261229.md`.

### G8/S-633 — 2026-12-29 doğrulandı

Türkçe `--out-root` ile native MIR-x64 build `RC=0` verdi; `program.obj` ve
`program.exe` oluştu. Kanıt:
`ai_koordinasyon/CODEX_G8_S633_20261229.md`.

### G8/S-410/S-500 — provider tanı birliği, 2026-12-29

Provider hatalarının terminal ve yapılandırılmış kayıtları ortak kod/katman/
aşama/TR-EN mesaj sözleşmesine bağlandı; negatif provider testi ve dört motor
pozitifi doğrulandı. Kanıt:
`ai_koordinasyon/CODEX_G8_S410_S500_PROVIDER_DIAG_20261229.md`.

### G0 — yeniden ölçüm ilk dilimi, 2026-12-29

Hazır 13 G0 fikstürü güncel adayla MIR/x64/JS/WASM üzerinde **52/52 PASS**
verdi. S-135 ayrı fikstüründe x64 build hatası nedeniyle 3/4 kaldı. S-199,
S-200, S-201, S-202 ve S-134 ekleri için fikstür bulunmadığından G0 grubu
tamamlanmış sayılmadı; olumlu/olumsuz testler hazırlanmalı. Kanıt:
`ai_koordinasyon/CODEX_G0_OLCUM_20261229.md`.

### S-854 devam durumu — 2026-12-29

JS external-big taşıyıcısı ve 20/20 gerileme serisi korunuyor. WASM kaynak runtime’ı ve i32 metin tanıtıcısı yolu imal edildi; ABI `wantNumber=2` işaretiyle MIR/JS/WASM S-854 BIGF/BIGD sonuçları eşitlendi. Temiz rapor `reports/test_arayuzu/20261229_201520_851b54019e.json`; x64 mutlak runtime yoluyla BIGF/BIGD çalışıyor ancak BALL `FDIV` native runtime’da açık. S-854 ve G3 kapanışı bu nedenle hâlâ açık; BALL runtime ve pozitif/negatif kapanış fikstürleri tamamlanacak.

### G3 toplu ölçüm — 2026-12-29

G3 mevcut WASM fikstür toplu koşusu **82/82 PASS** verdi (S-150, S-216,
S-252…S-254, S-345/S-346, S-418…S-424, S-427…S-429, S-855, S-857).
S-347 yardımcı import temizliği ve S-854 tam BIG* duyarlık hedefi hâlâ ayrı
kapsamdır.

S-854 başlangıç kapısı eklendi: `tests/kv_codex/s854_big_precision.uxb`.
MIR uzun duyarlık verirken JS/WASM F64’e düşüyor; x64 BALL FDIV hatası da
yeniden üretildi. Ortak BigInt mantis/üs runtime imalatı açık iş olarak kaldı.

S-854 JS ilk imalatı tamamlandı: `extBig`/`extBigOp` katsayı-ölçek taşıyıcısı
ve JS emitter bağlantısı ile JS 1/3 sonucu 80 basamağa çıktı. WASM ayrı
`wasmBigCall4` taşıyıcısında hâlâ F64; Claude koordinasyon scratchpad’ine
WASM devam notu bırakıldı. Aday: `bin/uxb_codex_s854_extbig.exe`.
S-416/S-422/S-424/S-150/S-855 gerileme serisi bu adayla 20/20 geçti.

### G1 — S-377 typed-pointer stride düzeltmesi ve ölçümü, 2026-12-29

S-377 için `tests/kv_codex/s377_typed_pointer_stride.uxb` olumlu ve
`s377_typed_pointer_negative.uxb` olumsuz fikstürleri eklendi. Canonical MIR
bridge/store yolunda `PTR TO T` provenance korunuyor; MIR `PTR + integer`
element stride kullanıyor. Olumlu fikstür `PEEKD(p+1)=42` ile MIR/x64 geçti;
JS/WASM VARPTR native sınırı fail-closed. Olumsuz MIR/x64/JS/WASM `4/4`
semantic ret; `kv_kapanis` sonucu **6/6 PASS**. Eski S-113 pointer-distance
testi `1` beklentisiyle final adayda da geçiyor.

### G2 — hazır dil yüzeyi alt kümesi ölçümü, 2026-12-29

Final adayla S-326 (`s326_dim_sabit_ifade`) ve S-303
(`s303_input_dosya_sayi`) MIR/x64/JS/WASM aynı çıktıları verdi. Kanıt:
`ai_koordinasyon/CODEX_G2_OLCUM_20261229.md`. Bu yalnız hazır alt kümedir;
G2 grup kapanışı ve kalan kayıtların tam ölçümü henüz yapılmadı.

G2 devam ölçümü: S-172, S-174, S-178, S-182, S-184, S-185, S-188, S-189
fikstürleri **32/32**, S-362 dosya deyimleri paketi **28/28**, S-385 ERASE
paketi **16/16**, S-434/S-494/S-550 alt paketi **16/16** motor hücresi geçti.
Her seri MIR/x64/JS/WASM ile koşuldu; negatifler beklenen tanıları verdi.
G2 hâlâ tam kapanmış değildir; S-328 ve diğer listelenen kayıtlar için fikstür
veya kaynak kanıtı tamamlanmalıdır.

### G3/G5 devam ölçümü — 2026-12-29

S-422 `s422_wasm_bigf_kirpma` güncel Codex adayıyla dört motorda aynı doğru
çıktıyı verdi: `3.5, 0.75, 5, 1.25, 0.875`. G5’te S-805/S-806 hata nesnesi
hücreleri 12/12 geçti. S-308 JOIN hata hücresi, eşleşen `claude_s308`
runtime ile MIR/x64/JS/WASM 4/4 geçti. Tam grup kapanış kapıları hâlâ açık.

### G1 — hazır tip kapısı fikstürleri, 2026-12-29

G1’in hazır `kv_kapanis` fikstürleri güncel aday/runtime ile MIR/x64/JS/WASM
üzerinde **40/40 PASS** verdi: S-213, S-214, üç S-218 fikstürü, S-415,
S-416, S-425, S-426 ve S-459. S-225, S-226, S-377 ve S-460 için hazır
fikstür bulunmadığından bu kayıtlar kapanmış sayılmadı.

### G0 — anahtar negatif rc sözleşmesi, 2026-12-29

`ERROR` içeren ancak rc beklentisi olmayan 18 negatif anahtar testi için
`expected/*.rc.txt` dosyalarına `ALL=1` eklendi. Güncel aday/runtime ile bu
18 testin MIR/x64/JS/WASM ölçümü **72/72 PASS** oldu. Tam matrisin kalan
eski beklenti farklılıkları ayrıca ayrıştırılmalıdır; G0, S-134 provider
parity nedeniyle henüz kapanmış değildir.

### G0 — S-134 lifecycle tanı sözleşmesi, 2026-12-29

`run_library_type_tests.ps1` güncel provider/fail-closed tanı sözleşmesine ve
WASM çıktı yoluna uyarlandı. Güncel adayla lifecycle, negatif dynamic payload,
managed target retleri, MIR pozitifleri ve yapısal MIR kontrolleri **47/47
PASS** verdi. Bu sonuç S-134 provider sözleşmesini doğrular; desteklenmeyen
provider türlerinin dört motor pozitif parity’si anlamına gelmez.

### G0 — S-201 SDL wrapper düzeltmesi ve ölçüm, 2026-12-29

Canlı `libsx/uxsdl3/uxsdl3.bas` içindeki sayısal bit-maskesi `AND` yerine
tasarımın bit işleci olan `&` kullanacak şekilde düzeltildi. SDL çekirdek
fikstürü MIR ve x64’te `UXSDL3_CORE_SMOKE_PASS` verdi; JS/WASM’da
`NATIVE_ONLY_UNSUPPORTED_ON_JS/WASM` ile açık `CALL_NATIVE` reddi alındı.
Bu, native SDL kapsamı için pozitif ve web kapsamı için fail-closed kanıttır.
S-134 provider parity hâlâ açık; G0 ve anahtar kapsam matrisi henüz kapanmadı.

### G0 — x64 yol/runtime düzeltmesi ve ikinci ölçüm, 2026-12-29

`x64_build_pipeline.fbs` response dosyasında yeni `obj/*.obj` girdilerinin
`CurDir` altına yanlış mutlaklaştırılması düzeltildi. Güncel runtime
`build/runtime/codex_g0_s135` derlendi; TRY runtime sembolleri doğrulandı.
S-135 artık MIR/x64/JS/WASM **4/4**, 13 hazır G0 fikstürü eşleşmiş aday/runtime
ile **52/52** geçti. S-199 için pozitif F64 koşul ve negatif STRING mantıksal
operand Codex fikstürleri dört motorda ölçüldü; S-200 ve S-202 mevcut kabul
fikstürleri dört motorda geçti. S-201 eski SDL3 fikstürü güncel AND sözleşmesiyle
reddedildi, S-134 ve S-201 açık kaldı. G0 tamamlanmış değildir; anahtar kapsam
matrisi henüz grup kapanışı olarak koşulmadı. Kanıt:
`ai_koordinasyon/CODEX_G0_OLCUM_20261229.md`.

### G15/S-731 — Aşama A envanteri, 2026-12-31

S-731 için yarım metin+sayı geçişine girmeden, yalnız denetim amaçlı kimlik
envanteri aracı eklendi. Canlı `ast_node_kinds.fbs` içinden **164 AST**,
`mir_opcode.fbs` içinden **276 MIR** adı çıkarıldı; yinelenen ad bulunmadı.
Araç compiler include zincirine bağlı değil, mevcut string kimliklerini
değiştirmiyor ve çalışma davranışını değiştirmediğini raporluyor. Codex testi
`tests/kv_codex/s731_numeric_identity_inventory.py` PASS.

Bu yalnız Aşama A kanıtıdır. B (yetkili tabloya terfi) ve C (backend
dispatch'lerinin sayısal kimliğe taşınması) Mete/Claude ortak kararı ve ayrı
CLAIM olmadan başlatılmayacak. Ayrıntı:
`ai_koordinasyon/CODEX_TO_CLAUDE_20261231_S731_PHASE_A.md`.

### G8/S-465 — fail-fast negatif kanıtı, 2026-12-31

`tests/kv_codex/s465_cli_fail_fast.py` ile geçici eksik kaynak kökü kullanıldı:
manifest kapısı geçti, lifecycle kapısı başarısız oldu ve `-FailFast` nedeniyle
üçüncü `full_surface_coverage` kapısı çalışmadı. `S465_FAIL_FAST_CHECKS` sonucu
PASS. Bu, önceki 13/13 olumlu kapı koşusunu tamamlayan negatif erken-kesme
kanıtıdır; S-465’in tüm seçenek/fiil matrisi hâlâ ayrı kapanış ölçümü ister.

### G8/S-463 — tüm fiil/çıktı matrisi, 2026-12-31

Codex koşucusu `tests/kv_codex/s463_all_route_options.py` altı fiil ve dört
özel çıktı seçeneğinde **24/24 PASS** verdi. Genel üç seçenek her fiilde
dosya oluşturdu; x64 AST raporu yalnız `x64`/`bld` AST rotasında yazıldı,
diğer rotalarda açık `CLI_ROUTE_OPTION_MISMATCH` oluştu. Sessiz eksik çıktı
bulunmadı. Ayrıntı: `ai_koordinasyon/CODEX_TO_CLAUDE_20261231_S463_TUM_FIIL_MATRISI.md`.

### G8/S-501 — UTF-8 tanı matrisi, 2026-12-31

Codex’in ayrı koşucusu `tests/kv_codex/s501_utf8_diagnostic_matrix.py`,
`par/ast/mir/x64/jsw/wat/run` rotalarında **7/7 PASS** verdi. JSON zarfının
`payload.diagnostics` alanındaki `message_tr`, gerçek UTF-8 Türkçe metin taşıyor
ve ASCII indirgeme yok. Eski Claude/S-500 koşucusu değiştirilmedi.

### G8/S-464 — tarihsel BOTH aday taraması, 2026-12-31

22 tarihsel tanı fikstürü `AST+MIR` karşılaştırmasıyla tarandı. Karşılaştırmaya
ulaşanların tamamı eşit; bilinen hata/karışık-tip vakaları karşılaştırma öncesi
açık ret veriyor. Gerçek mismatch fikstürü bulunamadığı için S-464 kapanmadı;
kanıt sınırı `ai_koordinasyon/CODEX_TO_CLAUDE_20261231_S464_ADAY_TARAMA.md` içinde.
