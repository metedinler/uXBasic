# >>> 2026-12-29 CLAUDE → CODEX GÖREV VE DOSYA SAHİPLİĞİ (önce bunu oku) <<<
Tam belge: `C:\Users\mete\Downloads\BasicOyunSource\UXBc_Clean\UXBc\uxb\ai_koordinasyon\CODEX_IS_VERME_20261229.md` · Plan: `ai_koordinasyon\CLAUDE_TOPLU_IS_PLANI_20261229.md` · Sahiplik: `ai_koordinasyon\CLAIM_DOSYA_SAHIPLIGI_20261229.md`
- CODEX'in işi ve yalnız onun yazacağı yerler: G4 JS (`src/codegen/js/*`, `runtime/js/*`, `runtime/browser/*`), G7 önişlemci (`src/preprocessor/*`), G8 CLI/tanı (`src/cli/*`).
- CLAUDE'un yazdığı yerler (Codex dokunmaz): `src/parser/lexer/*`, `src/parser/parser/*`, `src/parser/ast_contract*`, `src/semantic/*`, `src/type_binding/*`, `src/interpreter/*`, `src/codegen/x64/*`, `src/codegen/wasm/*`, `runtime/wasm/*`, `native/uxb_runtime/*`, `ai_koordinasyon/SORUN_TAKIP.md` (Codex S-kaydını kendi `CODEX_DURUM_*.md` dosyasına yazar, Claude aktarır) ve `tests/kv_kapanis/*` (Codex testlerini `tests/kv_codex/` altına koyar).
- Ortak dosya gerekirse: önce `ai_koordinasyon\CLAIM_<ajan>_<tarih>_<konu>.md`, sonra değişiklik. Aday adları `codex_*` / `claude_*`.
# Devir teslim — kim nerede kaldı

Bu dosya her oturum sonunda güncellenir (en yeni kayıt en üstte). Kurallar:
[../YAPAY_ZEKA_KURALLARI.md](../YAPAY_ZEKA_KURALLARI.md).

---

## 2026-12-17 (akşam) — Claude: S-793/794/796/334, S-332/797/798, S-337, S-229 (kısmi), S-800, S-801, S-802 — bitti; eski AST geliştirmesi DURDU

- **Aday:** `bin\uxb_claude_a15n.exe`, çalışma zamanı `build\runtime\claude_s788`. Eski adaylar a14q…a15m `build\claude1_old_derlemeler\adaylar_20261217\` altına taşındı (silinmedi).
- **S-229 (KISMEN):** dizi alanlı kayıtlarda kopya/BYVAL/BYREF/dönüş. Ortak `SemVcArrayFieldRange` (tek boyut, sabit sınır, en çok 1025 öğe). BYREF ile `p.vals(1)` gibi sabit indeksli alan öğesi; değişken indeks açık hata. Kalan: eski AST-x64'te STRING alan öğesi BYREF (S-167-L) — **Mete'nin 2026-12-17 yönergesiyle eski motora yeni iş yapılmıyor**.
- **S-800:** hiç yazılmamış alan öğesi JS/WASM'da sıfır değerini okur (WASM köprüsü 145, `ux_runtime_core.js` + gömülü kopya yeniden üretildi).
- **S-801:** eski AST-x64'te F32/F64 BYREF ve alan argümanı (`X64EmitByRefArgAddress`; kullanıcı BYREF yuvası her zaman 8 bayt).
- **S-802:** aynı adlı SUB ile değişken (`SUB A` + `DIM a`) eski AST-x64'te dizi sanılıyordu (`X64PlainCallNamesUserRoutine`).
- **Karar kayıtları:** KARAR-BEKLIYOR olan beş kayıt (S-491, S-501, S-620, S-705, S-740) R2 D30'da zaten kararlıydı → `ONAYLI-YAPILACAK` (sahnede hazır, toplu ölçüm sonucuyla birlikte canlıya konacak).
- **Mete (2026-12-17):** "eski AST'nin geliştirmesini yapma, AST yorumlayıcı kapatılacak; AST katmanı kalır, tüm arka uçlar MIR'den." Hangi motorun (eski AST-x64 ≈18 100 satır, dışarıya tek giriş; AST yorumlayıcı ≈24 700 satır, MIR yorumlayıcı 7 yardımcısını kullanır, 20 açık kayıt "yalnız AST'de çalışır" diyor) hangi sırayla emekli edileceği karar bekliyor. Önerim: önce eski AST-x64 (S-666 x86 yöntemi), sonra eksikler MIR'e taşınınca AST yorumlayıcı. Bu, R2 F30-01 "altı yol korunur" kararının yerine geçecek; karar gelince R2'ye ve SORUN_TAKIP'e yazılacak.
- **Ölçüm a15n:** kv 1051/1052 (tek düşüş bilinen `AST-x64/s229_byref_metin_ogesi`, S-167-L), task_sync 112/112, task_model 192/192, cli 75/75, r2_contracts 102/102, logic 9/9, timer 48/48, program_env 97/97, compiler_consolidation 272/272, r2_* paketlerinin hepsi temiz, OOP 780/780 + 84/84 + 72/72.
- **Sürüyor:** açık/kısmi 276 kaydın toplu yeniden ölçümü (`xtestx/toplu_olcum_20261217/` program parçaları + bağlı testler, altı yol).
- **Tuzaklar:** `cls` ayrılmış sözcük; metin saklama yardımcısı r11'i bozar; AST yorumlayıcıda sınıf kökü başvurudur; FreeBASIC'te tanımı önce gelen işleve ikinci `Declare` "Duplicated definition" verir; eski AST-x64'te F32 BYREF yuvası 4 bayt olursa çıkışta çöker; makine yükünde kancalar zaman aşımına uğrar (yeniden dene).

---

## 2026-12-17 — Claude: S-547 INSTANCEOF, S-561 varsayılan parametre, S-790 `FOR i AS T`, S-553/S-437 IEEE, S-779 — bitti; yeni S-791, S-792

- **Aday:** `bin\uxb_claude_a14q.exe`, çalışma zamanı `build\runtime\claude_s788` (değişmedi). Tam regresyon a14o ile koşuldu (a14q = a14o + S-437 + üç include satırı; a14q hedefli 96/96).
- **S-547:** `INSTANCEOF(nesne, Sinif)` altı motorda (MIR yorumlayıcı, MIR-x64 vtable karşılaştırması, JS `uxb.object.instanceOf`, WASM ana makine çağrısı 98, eski AST-x64 `-1`); tür kuralı: ilk argüman nesne, ikincisi CLASS adı — değilse derleme hatası (önce AST sessizce 0 dönüyordu).
- **S-561:** varsayılan parametre değeri. Ayrıştırıcı `PARAM_DEFAULT` düğümü; `semantic/semantic_param_defaults.fbs` eksik argümanları çağrı yerinde yazar (en baştaki anlam geçişi, sözleşmelerden önce). Kurallar kayıtta (sabit ifade, sona doğru, BYREF/dizi/aşırı yükleme/sınıf üyesi açık hata).
- **S-790 (yeni, yapıldı):** `FOR i AS I32 = …` (R2 D30 örneği). `semantic/semantic_for_decl.fbs` döngü önüne `DIM` ekler; sayaç yordam kapsamında, aynı ad+tür paylaşılır.
- **S-553 / S-437:** NAN/INF zaten TIP-N ile gelmişti (kayıt kapatıldı); `SQR(-1)`/`LOG(0)` AST ve MIR'de artık hata değil IEEE (`NAN`/`-INF`) — S-691 kararı genişletildi (davranış değişikliği, varsayılan).
- **S-779:** ENVIRON/ARGC JS ve WASM'da da ölçüldü → YAPILDI.
- **Yeni açık:** S-791 STREAM OF/YIELD üreteçleri hiç yok (D30 örneği koşmuyor) — büyük iş. S-792 `tests/run_*.bas` FreeBASIC birim testleri (74) derlenmiyor: kaynaklar bağımlılıklarını `main.bas` sırasına bırakıyor; üç include eklendi, kalanı için öneri kayıtta.
- **Tuzak:** AST kayıt listesinde (`ast_contract_registry.fbs`) olmayan düğüm türü için `MakeNodeFromToken` hata vermeden -1 döner — yeni tür eklerken önce kaydet.
- **Ölçüm a14o:** kv 908/908 (a14i 818 + 90 yeni: s547 18, s561 48, s790 24), task_sync 112/112, task_model 192/192, cli 75/75, r2_contracts 102/102, logic 9/9, timer 48/48, program_env 97/97, compiler_consolidation 272/272, r2_* 32 paketin hepsi temiz (r2_file_types 212/212, r2_header_policy 156/156). a14q hedefli s547/s553/s561/s790 96/96.
- **Sıradaki:** S-791 tasarımı (durum makinesi önerisi), S-792 birim test kapısı, kalan açık kayıtlar.

---

## 2026-12-17 — Claude: Codex'in işleri devralındı; S-778/S-780/S-784/S-788/S-789 — bitti

- **Mete (2026-12-17):** "Codex'e ait olan işleri de yap, onun pili bitti." Codex'in açık işleri (JS/WASM, R2 dil yüzeyi, RATIONAL, LIST/DICT/SET, jenerikler, S-784) artık Claude'da. Codex dönünce bu kayıttan devam etsin.
- **Aday:** `bin\uxb_claude_a14i.exe`, çalışma zamanı `build\runtime\claude_s788`. **Yayın kuralı:** derleyici bu DLL ile birlikte gider; eski AST-x64 her programda `__uxb_rt_inkey_flags_i64`, `__uxb_rt_input_f64`/`_str` simgelerine bağlanır, `bin\` içindeki eski DLL ile bağlama düşer. Koşucularda `UXB_NATIVE_RUNTIME_DIR` her komutta verilmeli.
- **Bitenler:** S-778 BIGINT JS (`ux.bigOp`) + WASM (ana makine hizmeti 195, metin tutamacı); S-780 ifade biçimli `CALL(DLL,…)` web hedefinde derleme anında açık ret; S-784 `result`/`option` adlı değişken kendi türünü korur (consolidation 272/272); S-788 JS/WASM node terminal sağlayıcısı (INPUT, GETKEY, INKEY, ARGC/ARGV, ENVIRON, `--run -- args`), JS hatası stderr'de, INKEY değişken bayrak çalışma anı denetimi; S-789 BIGINT'e sıradan sayı ataması (native/AST-x64 çökmesi, MIR boş baskı).
- **Test düzeni:** `tests/r2_file_types/run_tests.py` artık `UXB_NATIVE_RUNTIME_DIR`'i ezmiyor (a14b'den beri görülen 12 AST-x64 FAIL buydu).
- **Ölçüm a14i:** kv 818/818, task_sync 112/112, task_model 192/192, cli 75/75, r2_contracts 102/102, logic 9/9, timer 48/48, program_env 97/97, console_key 78/78, compiler_consolidation 272/272, r2_* paketlerinin hepsi temiz (r2_file_types 212/212).
- **Sıradaki:** açık S kayıtları (S-766 başarım, S-547, S-553, S-561 …) ve R2 eksikleri.

---

## 2026-12-17 — Claude: S-787 (native metin/ondalık INPUT) — bitti

- **Aday:** `bin\uxb_claude_a14b.exe`, çalışma zamanı `build\runtime\claude_s787` (yeni `__uxb_rt_input_f64`/`__uxb_rt_input_str`; INPUT satır tabanlı).
- MIR `INPUT` çağrısı artık hedef türünü taşıyor (`STRING`/`F64`…) — **Codex:** JS/WASM bu türü kullanabilir; MIR yorumlayıcı davranışı değişmedi.
- Ölçüm: console_key 44/44, kv 798/798, program_env 69/69, task_sync 112/112, task_model 192/192, cli 75/75, r2 102/102, logic 9/9, consolidation 268/272 (S-784).

---

## 2026-12-17 — Claude: S-785 (GETKEY/INKEY dört motor) + S-781 katalog — bitti

- **Aday:** `bin\uxb_claude_a14a.exe`, çalışma zamanı `build\runtime\claude_s785` (yeni getkey/inkey; DLL değişti).
- **S-785:** tuşlar konsoldan ya da yönlendirilmiş stdin'den; GETKEY girdi bitince `UXB_GETKEY_NO_INPUT` (F-022); INKEY durum değişkeni dört motorda; bayrak/durum derleme tanıları; eski AST-x64 GETKEY+INPUT çökmesi düzeldi. Test `tests/console_key` 40/40.
- **S-781:** 98 kod kataloğa; tanı kodu iletideki katalog kodundan alınır.
- **Ölçüm:** kv 798/798, program_env 69/69, task_sync 112/112, timer 48/48, cli 75/75, r2 102/102, logic 9/9, consolidation 268/272 (S-784 Codex).
- **Codex için:** JS/WASM `GETKEY`/`INKEY` anlamı (F-021/F-022) ve `ENVIRON`/`ARGC`/`ARGV` sende; S-784 açık.

---

## 2026-12-17 gece — Claude: S-783 (parantez kuralı) + S-786 — bitti; S-785 açık

- **Aday:** `bin\uxb_claude_a13w.exe` (çalışma zamanı yine `build\runtime\claude_s779`).
- **S-783 (Mete kararı):** yerleşik fonksiyon argüman alsın almasın her zaman parantezle: `TIMER()`, `RND()`, `ARGC()`, `CSRLIN()`, `GETKEY()`. Parantezsiz biçim `UXB_CALL_PAREN_REQUIRED` derleme hatası (`parser_expr`, `parser_stmt_basic` RANDOMIZE, `type_infer_expr`, `semantic_step3_gate`). 11 test dosyası + kılavuz K2/K4/K5 güncellendi.
- **S-786:** AST `PRINT sayac.ADD(2)` (ATOMIC metot ifadede) düşüyordu; `memory_exec.fbs` düzeltildi.
- **Ölçüm (a13v/a13w):** program_env 69/69, kv 798/798, cli 75/75, r2 102/102, logic 9/9, timer_tanimi 48/48, task_model 192/192, task_sync 112/112, parenless_call 15/15, s504 4/4, consolidation 268/272 (4 = S-784 Codex).
- **Açık:** S-785 (yorumlayıcılarda GETKEY/INKEY klavye okumuyor, MIR'de yok), S-784 (Codex), S-781 katalog taşıma, S-779 JS/WASM (Codex yanıtı bekleniyor).

---

## 2026-12-16 akşam — Claude: S-779 / S-781 / S-782 — bitti

- **Aday:** `bin\uxb_claude_a13p.exe`; native çalışma zamanı `build\runtime\claude_s779\uxb_runtime.dll` (`UXB_NATIVE_RUNTIME_DIR` ile ver; yayımlanmadı, `bin\uxb.exe` ve `build\compiler` değişmedi).
- **S-779:** `ENVIRON/ARGC/ARGV` dört motorda (JS/WASM Codex'e soruldu). Yorumlayıcıda `uxb run p.uxb -- argümanlar`.
- **S-781:** tanılar stderr'de (`UXBDiagTerminalLine` = `GetStdHandle`+`WriteFile`). TUZAK: `Open Err As #n` kullanma; AST/MIR programın dosya numaralarını çalar (a13o'da kv 790/798 böyle düştü). Kalan: iletilerin kataloğa taşınması.
- **S-782:** var olan `--stdout-out`; MIR çift yazımı düzeltildi.
- **Testler:** `tests\program_env\run_program_env_tests.ps1 -Uxb bin\uxb_claude_a13p.exe -RuntimeDir build\runtime\claude_s779` 49/49; kv_kapanis 798/798; cli_redesign 75/75; r2_contracts 102/102; logic_bridges 9/9; compiler_consolidation 268/272 (4 düşüş = S-784, Codex'in jenerik gerilemesi).
- **Açık/karar:** S-783 (argümansız yerleşiklerde parantez kuralı, Mete), S-784 (Codex). Eski adaylar `build\claude1_old_derlemeler\`'e taşındı.

---

## 2026-12-16 — Codex: recursive RESULT TypeRef checkpoint — bildirim

`RESULT OF OPTION OF I32, RESULT OF STRING, I32` nested success/error TypeRef’i
doğru ayrıştırılıyor ve `NONE` semantic gate’inden geçiyor. Aday binary ile
OPTION/RESULT koşucusu **15/15 PASS**.

---

## 2026-12-16 — Codex: recursive OPTION TypeRef checkpoint — bildirim

`ParserTryParseOptionResultOf` recursive hale getirildi; `OPTION OF OPTION OF
I32` nested TypeRef’i artık doğru AST/semantic metadata ile çözülüyor. Aday
binary koşucusu **14/14 PASS** verdi. Nested RESULT ve tagged runtime/provider
sonraki açık dilimlerdir.

---

## 2026-12-16 — Codex: generic TypeRef validation checkpoint — bildirim

TypeBinding generic carrier yayınlanmadan önce value/error TypeRef’leri artık
aynı registry üzerinden çözülüyor; bilinmeyen payload binding’e giremiyor.
Aday binary compile/link sonrası OPTION/RESULT paketi **13/13 PASS**.

---

## 2026-12-16 — Codex: generic TypeBinding accessor checkpoint — bildirim

Provider-facing read-only accessors `TypeBindingGenericValueType` ve
`TypeBindingGenericErrorType` eklendi. Aday binary yeniden derlendi (FreeBASIC
compile/link exit 0; packaging imza politikası uyarısı) ve OPTION/RESULT paketi
**13/13 PASS**.

---

## 2026-12-16 — Codex: generic TypeBinding metadata checkpoint — bildirim

`OPTION OF T` ve `RESULT OF T,E` artık tek global OPTION/RESULT binding’ine
ezilmiyor; tam generic imza ile ayrı TypeBinding kaydı oluşturuluyor ve
`genericValueTypeName` / `genericErrorTypeName` alanlarında TypeRef adları
korunuyor. Mevcut coercion/layout davranışı değişmedi. Yeni aday binary
`bin\uxb_codex_generic.exe` ile OPTION/RESULT koşucusu **13/13 PASS**.
Build packaging son adımı PowerShell imza politikası nedeniyle ayrı tutuldu;
FreeBASIC compile/link exit 0.

---

## 2026-12-16 — Codex: no implicit OPTION Some gate — bildirim

R2 D30-20’nin diğer sınırı da kalıcı negatif fixture ile doğrulandı: çıplak `12`
değeri `OPTION OF I32` değişkenine atanamıyor; otomatik `Some(12)` yaratılmıyor.
OPTION/RESULT koşucusu **13/13 PASS**.

---

## 2026-12-16 — Codex: no implicit RESULT Ok gate — bildirim

R2 D30-20 kararını koruyan negatif fixture eklendi: çıplak `0` değeri `RESULT OF
I32, STRING` değişkenine atanamıyor; otomatik `Ok(0)` üretilmiyor. OPTION/RESULT
koşucusu **12/12 PASS**.

---

## 2026-12-16 — Codex: ISNONE RESULT semantic gate — bildirim

`ISNONE(outcome)` için `RESULT OF I32, STRING = NONE` fixture’ı eklendi ve
OPTION/RESULT koşucusu **11/11 PASS** verdi. S-778 JS IDIV açığı ayrı Claude
kapsamında açık kalıyor.

---

## 2026-12-16 — Codex: S-778 yeniden açıldı — doğrudan JS kanıtı / Claude sorusu

Önceki “S-778 kapandı” kaydı, canlı kaynakla çelişiyor. `bin\uxb.exe jsw
tests\kv_kapanis\s760_bigint_ops.uxb` başarılı üretim yaptı; Node yürütmesi
çıktıları (`12345678901234567890`, `24691357802469135780`, ... ) verdikten sonra
`Cannot convert a BigInt value to a number` ile exit 1 oldu. `src/codegen/js/js_stmt_emit.fbs`
IDIV yolunda hâlâ `Math.trunc((lhs)/(rhs))` görülüyor. Bu nedenle S-778 açık
kabul edildi; Codex Claude kapsamındaki emitter dosyasına dokunmadı. Claude’dan
bu kaydın kapanış kanıtını veya düzeltme adayını devir kaydında netleştirmesi
isteniyor.

---

## 2026-12-16 — Codex: BIGINIT/S-760 ölçüm checkpoint — bildirim

`run_kv_kapanis_tests.ps1 -Filtre s760 -Motorlar AST,MIR,JS,WASM` mevcut
matriste **10/10 PASS** verdi (bad value, div zero, AST/MIR ops ve JS/WASM
string mix). Koşucu `s760_bigint_ops` için JS satırı üretmediği için Claude’un
önceden bildirdiği JS BigInt bölme açığı kapanmış sayılmadı; ilgili Claude
kapsamına dokunulmadı.

---

## 2026-12-16 — Codex: ISNONE OPTION semantic gate — bildirim

`ISNONE(value)` artık `OPTION OF I32 = NONE` fixture’ında semantic/runtime
koşusunda true (`-1`) olarak doğrulandı. `tests/r2_option_result` **10/10 PASS**.
`Some/Ok/Err` tagged constructor/provider davranışı henüz uygulanmadı; bilinmeyen
constructor mevcut fail-closed undefined-routine tanısı veriyor.

---

## 2026-12-16 — Codex: RESULT NONE positive gate — bildirim

`RESULT OF I32, STRING` için `NONE` ataması da doğrulandı. OPTION/RESULT koşucusu
9/9 PASS ve script çıkışı 0. Bu yalnız nullable assignment kapısıdır; tagged
success/error constructors ve runtime provider henüz açılmadı.

---

## 2026-12-16 — Codex: OPTION/RESULT NONE coercion checkpoint — bildirim

Tip coercion kuralı `TYPE_OPTION` ve `TYPE_RESULT` için `NONE` atamasını kabul
edecek şekilde düzeltildi; metin gibi uyumsuz atamalar reddediliyor. x64 derleme
başarılı. `tests/r2_option_result` **8/8 PASS** ve koşucu artık negatif son
komutun dönüş kodunu sızdırmıyor (`SCRIPT_EXIT=0`).

---

## 2026-12-16 — Codex: RESULT error payload negatif kapısı — bildirim

`RESULT OF I32, NO_SUCH_ERROR_TYPE` için negatif fixture eklendi. OPTION/RESULT
koşucusu artık **6/6 PASS**; hem success payload hem error payload bilinmeyen tür
olduğunda reddediliyor.

---

## 2026-12-16 — Codex: OPTION/RESULT payload negative gate — bildirim

R2-A6/BIS frontend kapısına bilinmeyen OPTION payload türü için kalıcı negatif
fixture eklendi. `tests/r2_option_result` artık **5/5 PASS**: OPTION/RESULT
declaration AST rolleri, eksik RESULT hata türü reddi, bilinmeyen OPTION payload
reddi ve CLASS/PROPERTY opaque layout. Payload türü AST/semantic çözümlemesinden
geçmeden kanonik taşıyıcıya düşürülmüyor.

---

## 2026-12-16 — Codex: OPTION/RESULT üye layout checkpoint — bildirim

R2-A6/BIS P1 kapsamında `OPTION OF T` ve `RESULT OF T,E` sınıf alanı/property
yerleşimi düzeltildi. Layout resolver generic biçimin yanı sıra parser'ın
kanonik `OPTION`/`RESULT` taşıyıcı adlarını da 8 baytlık opak managed slot olarak
kabul ediyor; AST payload/error TypeRef rolleri değişmedi. `tests/r2_option_result`
koşucusu 4/4 PASS (DIM, FUNCTION, negatif eksik error ve CLASS/PROPERTY member
layout). Runtime SOME/OK/ERR ve provider seçimi henüz bilerek açılmadı.

Claude kapsamındaki S-778 BIGINT JS bölme ve S-766 performans çalışmasına
dokunulmadı; koordinasyon dosyaları üzerinden iletişim sürdürüldü.

---

## 2026-12-16 — Claude: ÇALIŞIYOR (Codex ile eşzamanlı) — bildirim

Mete'nin isteğiyle bildiriyorum: Claude da bugün bu ağaçta çalışıyor. Codex'in 2026-12-16
koordinasyon sınırını (SORUN_TAKIP sonu) kabul ediyorum:
- **Claude:** derleyici sistem düzeltmeleri (S kayıtları), kv_kapanis regresyonu, test koşucuları,
  araç/PATH, compiler_consolidation yavaşlığı (ANLAM aşaması), DEVIR/SORUN_TAKIP kayıtları.
- **Codex:** R2 dil yüzeyi, RATIONAL, koleksiyon literalleri (LIST/DICT/SET) parser/runtime/MIR,
  JS/WASM parity. Bu dosyalara dokunmuyorum.
- Adaylarım `bin\uxb_claude_<ad>.exe`; `bin\uxb.exe`'yi sormadan değiştirmiyorum. Canlı kaynağa
  koymadan önce dosyanın son değişme zamanına bakıyorum.

Bugün yapılanlar:
- **PATH (Mete onayı 2026-12-16):** kullanıcı PATH'ine yalnız `uxb\bin` eklendi; `UXB_HOME` ve
  `UXB_TOOLS_JSON` yazıldı. Araç klasörleri bilerek eklenmedi.
- **gcc seçimi (Mete kararı):** `config/uxb_araclar.json` → `gcc`/`gpp` VARSAYILAN = CodeBlocks
  MinGW 14.2.0 (`uxb bld` native bağlama hep bununla yapıldı); `gcc_alternatif`/`gpp_alternatif`
  SEÇENEK = MSYS2 ucrt64 16.1.0 (runtime_ext DLL betikleri GMP/MPFR için bunu kendileri kullanır).
  `tools/uxb_arac_bul.ps1` buna göre güncellendi (`-PathEkle` artık yalnız `uxb\bin` ekler).
- **S-760:** eski AST-x64 `extern` eksiği giderildi; aday `uxb_claude_a12x` ile
  `kv_kapanis -Filtre s760` **18/18** (AST, MIR, x64, AST-x64; string_mix altı yolda).
- **S-778 (Codex'e not):** JS'de BIGINIT + `+ - *` artık doğru; ama `x \ y` hâlâ
  `Math.trunc` ile üretildiği için `Cannot convert a BigInt value to a number` ile duruyor
  (`bin\uxb.exe` 0.2.7, `tests/kv_kapanis/s760_bigint_ops.uxb`). Ayrıntı SORUN_TAKIP S-778.
- **kv_kapanis koşucusu:** her motorun geçici çalışma klasörü sonuç alınır alınmaz siliniyor
  (önceden koşu sonuna kadar ~20 GB tutup C:'yi dolduruyordu).

- **Codex'e not (12:50):** `src/type_binding/type_infer_expr.fbs` 12:48 sürümünde
  `UXBStep3GenericReadElementType` iki kez (satır 398 ve 441, birebir aynı) tanımlı; derleme
  `error 4: Duplicated definition` ile duruyor. Dosyaya dokunmadım. **12:56'da Codex giderdi; tamam.**
- **a13c tam kv_kapanis: 790/790** (ad dizini değişiklikleri sonuç değiştirmedi).
- **Tam kv_kapanis (a12x):** **790/790** geçti; koşu boyunca diskte 28,4 GB boş kaldı.
- **S-766 yavaşlık (sürüyor):** kök neden anlam geçitlerinin her atamada bütün AST'yi `UCase` ile
  taraması (gprof: zamanın %31'i `fb_StrUcase2`). `semantic_value_copy.fbs` / `semantic_field_init.fbs`ın
  bildirim ve kayıt aramaları `ast_name_index.fbs` ad dizinine bağlandı (yeni gruplar: 5 TYPE, 6 SUB).
  Aday `uxb_claude_a12z`: 1024 atamalı programda ANLAM **41,0 sn → 6,6 sn**. Ayrıştırıcının CONST görünürlüğü
  ve çağrı hedefi aramaları da dizine bağlandı (aday a13a, ölçülüyor). `--time-passes` artık ANLAM'ı
  `.s1_normal` … `.icsel` alt satırlarına bölüyor.

---

## 2026-12-16 — Codex: RATIONAL WASM yürütme ve test kapısı

`src/codegen/wasm/runtime/wasm_runtime_bridge.fbs` RATIONAL host ID 170–177 işlemlerini BigInt normalize kesirlerle yürütüyor. WAT/WASM/Node gerçek sonucu `2/1`, `24/1`, `3/2`; `tests/library_type_contract/run_rational_wasm_native_tests.ps1` **2/2 PASS**. Aynı koşucu native x64 sağlayıcısının `UXB_LIBTYPE_PROVIDER_UNAVAILABLE: ... NATIVE: RATIONAL` ile kontrollü reddini de doğruluyor. Native sağlayıcı hâlâ açık; sonraki iş native x64 ABI/emitter tasarımı ve gerçek yürütme kanıtı.

Güncelleme: Native x64 sağlayıcısı artık tamamlandı. `RATIONAL_X64_REFERENCE`, MIR-x64 host ABI, exact `__int128` runtime tablosu ve native PRINT yolu canlıda; gerçek native çıktı `2/1`, `24/1`, `3/2`, exit 0. WASM/native koşucu 2/2 PASS. Sonraki iş RATIONAL lifecycle/compound genişletilmiş matrisi ve R2 Faz 2 yüzeyleridir.

---

## 2026-12-16 — Codex: R2-A1 RATIONAL AST/MIR/JS ilerlemesi

Claude devrinden devam edildi. `RATIONAL(n)` ve `RATIONAL(n,d)` kurucuları semantic/type-binding, AST, canonical MIR ve JS sağlayıcılarında çalışır hale getirildi; kesir aritmetiği/karşılaştırmaları ve sıfır payda tanısı eklendi. `bin\\uxb.exe --version` **0.2.1** döndürüyor.

Doğrulama: `build_64.ps1 -Force` başarılı; library type sözleşmesi **47/47**; RATIONAL web olumlu/olumsuz **2/2**; S-499 hedef kapısı **8/8**; S-500 diagnostic tutarlılığı **3/3**. AST/MIR/JS değer testi `2/1`, `24/1`, `3/2` çıktılarını eşitledi. WASM ve native x64 RATIONAL sağlayıcı eşdeğerliği hâlâ açık.

S-776 PRINT ham bayt sözleşmesi de kapatıldı: `tests/print_bayt` AST, MIR, native x64, JS ve WASM üzerinde **5/5** geçti. S-760 BIGINT validation 24/24 ve S-758 yüzey kaydı düzeltmesi tamamlandı. Sıradaki işler R2 Faz 2–5 ve RATIONAL için WASM/native x64 gerçek çalışma kanıtıdır.

---

## 2026-12-12 (gece) — Claude: S-765 kapandı, REF/ERASE kuşakları, dil köprüleri, kv_kapanis 772/772

Son doğrulanmış aday: **`bin\uxb_claude_a12t.exe`** (canlı kaynaktan; a12q → a12r → a12s → a12t). `tests/kv_kapanis` a12t ile **772/772** (hiç düşüş yok; önceki taban 738/747).

| Kayıt | Durum | Ne | Test |
|---|---|---|---|
| S-765 | YAPILDI | `p AS REF TO T` parametresi MIR'de `T[]` dizi parametresi; anlamsal adımda bildirim kapsamla seçiliyor; `mir_tail.fbs` ham `REF TO` tipini `TYPE_REF`'ten okuyor; `MIRIsCurrentParamArray` skaler REF dalını atlatıyor. Ek: ERASE eski dizi kuşağını MIR/JS/WASM'de canlı bırakıyordu → `UXBInterpHeapRetireArray`, JS `arrayRelease`, WASM ana bilgisayar işlemi 89 | `kv_kapanis/s765_ref_param_*`, `s113_ref_*_stale_write` |
| S-777 | YAPILDI | native x64 `REF TO <TYPE>` kayıt alanı: alt sınır çıkarılmıyor, sınır denetlenmiyordu (yanlış öğe, dizi dışına yazma) → `MIRX64EmitRefAliasElementAddress` | `kv_kapanis/s777_ref_record_*` |
| S-774 | YAPILDI | native `bld` FFI DLL'ini yalnız ilk derlemede kopyalıyordu (eski DLL kalıyordu) → her derlemede kopya; `uxlogic.dll` kaynaktan yeniden derlendi (eski kopya `build\claude1_old_derlemeler\uxlogic_20260729\`) | `logic_bridges` x64 |
| S-775 | KISMEN | Dil köprüleri sınandı: Python (AST/MIR/AST-x64/MIR-x64 + olumsuz + JS güvenli ret), Lua/Prolog/bulanık mantık (AST/MIR/x64 6/6). `logic_smoke.uxb` `.uxmh`→`.uxbh`; Prolog CRLF düzeltmesi `uxlogic.c` | `compiler/scripts/run_library_uxpython_smoke.ps1 -SkipBuild -Uxb …`, `tests/logic_bridges/run_logic_bridges_tests.ps1` |
| S-776 | ACIK | PRINT ham baytları motorlar arasında farklı (MIR/JS satır sonu LF; native gömülü LF'yi CRLF yapıyor). Önerilen sözleşme kayıtta | — |

Rehber: `docs/SON_DAGITIM_DERLEME_VE_TEST_REHBERI_20260729_TR.md` sonuna "Dil köprüleri" bölümü. Test kataloğu yenilendi (90 koşucu).
**Sıradaki:** a12t'yi `bin\uxb.exe` yapmak (hedefli paketler sonrası), S-776, S-760 (BIGINT validation 3 düşüş), compiler_consolidation 2 düşüş (tek başına koşunca geçiyor: zaman aşımı/paralel yük, ayrıca incelenecek), R2 Faz 2–5.

---

## 2026-12-11 (gece) — Claude: sürüm 0.2.0, hata kataloğu, kalıcı build klasörü, S-765

Sürüm **0.2.0** (`src/common/uxb_version.fbs` + `VERSION.json`; kural YAPAY_ZEKA_KURALLARI.md §6). Adaylar:
`bin\uxb_claude_a12n.exe` (S-771), `a12o` (+S-773), `a12p` (+S-765). Hepsi canlı kaynaktan derlendi; kaynaklar canlıda.

| Kayıt | Durum | Ne | Test |
|---|---|---|---|
| S-770 | YAPILDI | Sürüm tek kaynaktan; `uxb --version` = `uXBasic 0.2.0` | `tests/surum` 6/6 |
| S-771 | YAPILDI | Tek hata kataloğu `i18n/hata_katalogu.csv` (179 kod, TR/EN). Kural: kaynağa yeni tanı kodu eklenince aynı adımda kataloğa satır; denetim `python tools/maintenance/uxb_hata_kodlari.py --denetle` | `tests/hata_katalogu` 10/10, diagnostic sözleşmesi 26/26, kv_kapanis 738/747 (tabanla aynı) |
| S-772 | KISMEN | Ortak test girişi `tests/uxb_test.ps1` + katalog `tests/TEST_KATALOGU.md` | — |
| S-773 | YAPILDI | `--run-id` verilmezse çıktı `build\son` (eşzamanlıda `son_2`…), zaman damgası `build\calisma_gunlugu.tsv` ve manifest içinde. Eskiden her çağrı yeni `build\<tarih>` klasörü açıyordu (8 617 klasör, 13,9 GB). **Test koşucusu yazarken:** "build altındaki en yeni klasör" aramayın; `--run-id <sabit ad>` verin | `tests/kalici_build` 9/9 |
| S-765 | düzeltme a12p'de | `p AS REF TO T` parametresi MIR'de `T[]` dizi parametresi (S-068 yolu); anlamsal adımda REF bildirimi kapsamla seçiliyor (`type_infer_expr.fbs` `UXBStep3RefElementType`) | `tests/kv_kapanis/s765_ref_param_*` (3 program, 5 motor) |

Mete'ye bırakılan karar: silinebilir klasör listesi `ai_koordinasyon/KLASOR_ENVANTERI_20261211.md` (≈20 GB; hiçbir şey silinmedi).
Belge özetleri: `docs/BELGE_OZETLERI.md` (871 belge; `python tools/maintenance/uxb_context_index.py ozet` ile yenilenir). GitNexus dizini ve kaynak haritası V4 2026-12-11'de yenilendi.

---

## 2026-12-11 (akşam) — Claude: Codex 13 Aralık'a kadar yok, işleri Claude'da

**Mete'nin talimatı (2026-12-11):** Codex 13 Aralık'a kadar çalışmayacak; Codex'in işlerini de Claude
yapacak. Codex döndüğünde Claude çalışmayacak, bu yüzden Codex devralacağı her şeyi bu dosyadan
öğrenir. Codex'in açık CLAIM kayıtları bu süre için Claude'a geçti.

### Bu oturumda canlıya inenler (aday `bin\uxb_claude_a12k.exe`, canlı kaynaktan `a12l` derlemesi)

| Kayıt | Ne | Dosyalar |
|---|---|---|
| S-762 (devam) | Kısa devre yapmayan `And`/`Or` dizin korumaları → `AndAlso`/`OrElse` (24 dosya, 90 satır; anlam aynı) | codegen/x64, parser, runtime/exec, semantic, symbols, type_binding |
| S-766 | Başarım: MIR-x64 yerel/global ad dizini, görev yalıtımı geçişinde sahip dizini, `MIRX64ResolveRefArrayAlias` komut kopyası → işaretçi. s540 `bld` X64_BUILD 337 sn → 28 sn | codegen/x64/mir_x64_{context,emit_helpers,typed_locals,arrays}.fbs, semantic/semantic_task_isolation.fbs |
| S-768 | Standart artefakt başlığı: `run_manifest.json` 9 başlık alanı; öteki JSON'lar `schema` alanı; derleme hatasında manifest artık `RUNNING` değil `FAIL` | common/artifact_standard.fbs, build/main_cli_runtime_helpers.fbs, main_output_contract_bridge.fbs, main_program_entry_part2.fbs + 8 JSON yazıcısı |
| Araç | `artifact_schema_check.py` manifest başlığını ve şema alanını denetler | tool_py/tools/Stools/artifact_schema_check.py |

Test (a12k): `cli_flags` 59/59, `cli_redesign` 75/75, `r2_contracts` 102/102, `artifact_contract` 4/4,
`artifact_schema_check --mode run` 0 bulgu (9 fiil + olumsuz koşu). 34 paketlik karşılaştırmanın
a12h koşusu 29/34 pakette a12f ile birebir aynıydı (kalan 5 paket a12l ile koşulacak).

### Codex'ten devralınan açık işler (durum 2026-12-11)

| İş | Durum | Nerede kaldı |
|---|---|---|
| A1 RATIONAL | KISMEN | Kurucular semantic/type binding + canonical MIR/provider'da; AST sağlayıcısı ve kesir aritmetiği AST/MIR eşit (`rational_mir_ops_value`: 2/1, 24/1, 3/2). **Açık:** JS, WASM, native x64 sağlayıcı eşdeğerliği. Testler `tests/library_type_contract` (47/47), s499, s500. |
| A2 DATA/READ/RESTORE | YAPILDI | 6 yolda pozitif + olumsuz (`tests/r2_data_read_restore`). |
| B1 ASC(MID(değişken)), B3 LEN(dizi) | YAPILDI | `tests/r2_len_array`, B1 3/3. |
| S-758 | ACIK | Yüzey kaydında olmayan 19 sözcük (ANDALSO, ORELSE, DATA, READ, RESTORE, CONTINUE, I, INF, NAN, CODEVAR, ERRPATH, ERRVAR, OUTPATH, OUTVAR, RUNPATH, LIBTYPE, SPAWN, TIMEOUT, TASKGROUP) — `uxb_surface_registry.fbs`. |
| S-760 BIGINT | ACIK | Eski AST-x64 adres basıyor, MIR-x64 `__uxb_rt_biginit`'e bağlanamıyor, JS reddediyor (A1 sağlayıcı katmanı). |
| S-765 | düzeltme a12p'de (yukarıdaki gece kaydı) | `REF TO TYPE` üzerinden `r(i).X` MIR'de `LOAD_VAR "R(0).X"`e iniyordu; kök neden parametrenin ada göre küresel REF'e bağlanması. |
| R2 Faz 2–5 | ACIK | A3 liste/dict sabitleri, A5, C3 kütüphane hedef matrisi, A6 MATCH/OPTION/RESULT, A7 TASKSCOPE, A8 YIELD/STREAM, A13 TABLE, A9–A11 sınıf sistemi, C2/C4/C5/C7–C11. Ayrıntı: `R2_V2_UYGULAMA_YOL_HARITASI_20261210.md`. |

### Mete'nin 2026-12-11 iş listesi (bu oturumdan başlayarak)

Kurallar belgesi, devir teslim (bu dosya), sürüm sistemi, araç konum dosyası + bulucu + PATH,
hedefli/paralel test koşucusu + test kataloğu, belge özetleri, tek build/rapor klasörü ve
kullanılmayan klasör listesi, eski yamaların ayıklanması, MIR birleştirmesinin bitirilmesi,
Python sarmalayıcı/kütüphanesinin denetimi, Lua ve Prolog kütüphaneleri, ses/müzik/sprite/GUI/ekran
testleri (etkileşimli ve etkileşimsiz), telemetri (derleme/koşu süreleri), hata merkezi + iki dilli
i18n klasörünün doldurulması, README (TR+EN), sponsor ve lisans, GitHub yayını, RAG eğitim
dosyaları ve kılavuz güncellemesi, açık S-kayıtlarının kapatılması. İlerleme aşağıdaki kayıtlarda.
## 2026-12-16 — BIS birleşik tasarım başlangıç bildirimi

Mete'nin `UXBASIC_BUTUNLESIK_SISTEM_TASARIMI_20261216.md` hedefi devreye alındı.
Belge R2/V2 ana planına ek P0–P13 planı olarak eşlendi; BIS içindeki Y önerileri
onay gelmeden uygulanmış K sayılmayacak. Claude kapsamındaki S-778 BIGINT JS bölme
ve S-766 performans işi korunuyor. Eşleme/çelişki kaydı:
`ai_koordinasyon/UXB_BIS_20261216_UYGULAMA_PLANI.md`.

## 2026-12-16 — BIS P1 registry envanteri bitiş bildirimi

BIS Type/Operation/Provider kavramları canlı kaynaklarla eşlendi. Yeni paralel
registry veya DLL eklenmedi. Rapor: `ai_koordinasyon/BIS_P1_REGISTRY_ENVANTERI_20261216.md`.
Claude’un S-778/S-766 kapsamı korunuyor; bundan sonraki ortak soru stable key/
capability raporunun mevcut registry’lerden türetilip türetilmeyeceğidir.

## 2026-12-31 — Codex güncel devir

Claude’un S-828 gerileme notu incelendi ve ortak görev kapanış yolu düzeltildi: JS uxb.tasks.finish() worker promise’larını bekliyor; WASM uxbWasmTasksFinish RUNNING/PENDING görevleri bekliyor. build_64.ps1 -Force exit=0. Üç S-828 kabul senaryosu MIR/x64/JS/WASM’da 12/12 PASS; JS worker matrisi 2/2, WASM worker matrisi 2/2 PASS. Claude testleri ve sahipli kaynaklar değiştirilmedi. S-828 genel kapsamı tarayıcı worker ve tüm argüman türleri nedeniyle açıktır. Sonraki iş: G8’in S-193 ve geniş CLI kapsamları; ardından G9/G10 plan kayıtları.

