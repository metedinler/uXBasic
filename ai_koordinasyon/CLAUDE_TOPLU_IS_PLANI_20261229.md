# Claude toplu iş planı — 2026-12-29

Kaynak: `ai_koordinasyon/SORUN_TAKIP.md` içinde YAPILDI olmayan 332 kayıt (`reports/acik_kayitlar_20261229.tsv`), R2 v5 kalanları, Mete'nin 2026-12-29 kararları.

**Gruplama ilkesi:** aynı kod katmanına dokunan kayıtlar tek grupta toplandı. Böylece bir grup tek tasarım okumasıyla, tek seferde yazılabilir, tek regresyonla doğrulanabilir.

**Kalite kuralı:**
- Her kayıt kendi olumlu ve olumsuz testiyle kapanır.
- Testler dört ürün motorunda (MIR, x64, JS, WASM) koşulur.
- Test gevşetilmez.
- Her gruptan sonra kv_kapanis + anahtar_kapsam matrisi koşulur ve yedek alınır.

**Kapsam dışı (S-803 donduruldu):** yalnızca AST yorumlayıcısına veya eski AST-x64'e ait kusurlar: S-089, S-090, S-091, S-092, S-157-L, S-237, S-269, S-474, S-538, S-631. Kayıtları kalır, kod yazılmaz.

Büyüklük ölçeği:
- **K:** bir iki oturum.
- **O:** birkaç gün.
- **B:** bir hafta ve üstü.

| Grup | Konu | Büyüklük | Kayıtlar |
|---|---|---|---|
| G0 | Bayat kayıt denetimi (durumu yazılmamış eski kayıtlar yeniden ölçülür, çalışanlar testle kapanır) | K | S-171…S-190, S-199…S-202, S-134/S-135 ekleri |
| G1 | Tip kapısı ve örtük dönüşüm katılığı (`type_infer_expr`, `semantic_step3_gate`) | O | S-213, S-225, S-226, S-459, S-460, S-425, S-426, S-218, S-377, S-214, S-415, S-416, S-166 |
| G2 | Dil yüzeyi eksikleri (ayrıştırıcı + MIR) | O | S-174, S-172, S-178, S-182, S-184, S-185, S-188, S-189, S-327, S-328, S-326, S-385, S-362, S-494, S-550, S-303, S-434 |
| G3 | WASM eşitliği (`codegen/wasm`, `runtime/wasm`) | B | S-216, S-252…S-255, S-418…S-423, S-427…S-429, S-346, S-347, S-310, S-150, S-344, S-345, S-481 |
| G4 | JS eşitliği | O | S-215, S-245, S-408, S-436, S-249, S-432, S-341, S-343, S-363, S-289 | KISMEN: S-215 8/8, S-245/S-408 16/16 + 8/8, S-249 8/8, S-432 12/12, S-341 4/4 ve S-363 gerçek DOM PASS; S-289 oracle/karar, S-436 eski beklenti ve kalan G4 kayıtlarının SORUN_TAKIP uzlaştırması Claude ile bekliyor. |
| G5 | Hata, TRY ve çıkış kodu birliği | O | S-301, S-361, S-806, S-308, S-309, S-438, S-439, S-203, S-501 |
| G6 | Koleksiyon, yineleyici, lambda ve TUPLE tamamlama | O | S-221, S-222, S-293, S-331, S-359, S-388, S-135, S-791, S-849, MAP/FILTER/REDUCE, S-843 ve S-552 kalanı, S-551 |
| G7 | Önişlemci paketi | O | S-274…S-278, S-282, S-284, S-318, S-320, S-367, S-369, S-370, S-286, S-405, S-406 |
| G8 | CLI ve tanı çıktıları | K–O | S-447, S-452…S-458, S-462…S-471, S-477, S-410, S-500, S-456, S-193, S-170, S-633 |
| G9 | OOP tamamlama | B | S-230, S-234, S-235, S-335, S-375, S-378, S-411, S-414, S-556…S-560, S-555, S-595, S-594, S-587…S-589, S-811, S-314, S-354, S-714, S-705, (deneysel S-590…S-593 en sona) |
| G10 | Sayı aileleri | B | S-078, S-079, S-424, S-495, S-085, S-387, S-365, S-352, S-435, S-291 |
| G11 | FFI, bellek, işaretçi | B | S-076, S-113, S-330, S-358, S-391, S-546, S-272, S-273, S-315…S-317, S-380, S-355, S-491, S-357, S-056, S-094 |
| G12 | Görev ve eşzamanlılık | B | S-238…S-241, S-306, S-307, S-338, S-149, S-147, S-395…S-401, S-828, S-339, S-340, S-402 |
| G13 | Metin ekranında çizim (S-812: FreeBASIC çekirdeğiyle, terminalde) | O | S-812 |
| G14 | Kütüphane sarmalayıcı kusurları (C/DLL) | B | S-256…S-268, S-287, S-311…S-313, S-348…S-351, S-364, S-489, S-052, S-075, S-169, S-191 |
| G15 | Altyapı ve hız | B | S-731, S-117, S-111, S-766, S-371…S-373, S-475, S-153, S-196 |
| G16 | Belgeler ve araçlar (her grupla birlikte) | O | S-707, S-708, S-478, S-204, ◇ HEDEF işaretleri (192), S-383, S-384, S-390, S-493, S-620, S-718, S-758, S-792 |

## Çalışma sırası
1. G0, G1, G2: küçük ve hızlı kapanır; sonraki grupların tabanını sağlamlaştırır.
2. G3, G4: motor eşitliği; R2 "dört motor aynı davranır" hedefi.
3. G5, G6, G7, G8.
4. G9, G10, G11, G12.
5. G13, G14, G15.
6. G16 her grupla birlikte yürür.

## Çalışma kuralı (Mete, 2026-12-29)
Bir grup çalışılırken bulunan HER hata aynı anda düzeltilir; ayrıca:
- SORUN_TAKIP'te kendi S-kaydını alır (kök neden, düzeltme, test);
- düzeltildiyse aynı kayıt `YAPILDI` olur, düzeltilemiyorsa ilgili G grubuna yazılır ve o grubun ilk işi olur;
- yarım, eksik ya da yapılmamış her şey ilgili G grubunun kayıt listesine eklenir.

## İlerleme
| Grup | Durum | Ayrıntı |
|---|---|---|
| G0 | BİTTİ | 13 eski kayıt kanıt testiyle YAPILDI; S-850 açıldı ve düzeltildi (tip eki iletisi `UXB_TYPE_SUFFIX`) |
| G1 | BİTTİ (S-377 → G11) | YAPILDI: S-213, S-459, S-460, S-425, S-426, S-166, S-415, S-214, S-225, S-226 (yeni `UXB_ARG_TYPE`), S-218 (yeni `UXB_OLD_TYPE_NAME`), S-416 (MIR BIGF/BIGD/BALL); yan bulgu S-851 (PARAM_DEFAULT ast) YAPILDI |
| G2 | BİTTİ (regresyon a19t/a19u) | YAPILDI: S-327, S-328, S-385 (ERASE + ERASE(a), çok boyut reddi), S-362 (KILL/MKDIR/RMDIR/NAME, WRITE [#], LINE INPUT [#], DIR), S-494 (INPUTF), S-434 (OPEN hatası TRY ile dört motorda yakalanır, ortak `UXB_FILE_OPEN` iletisi), S-303 (x64/WASM INPUT # sayı), S-326 ve S-550 kanıt testi; S-172…S-189 önceden YAPILDI. Yan bulgular: S-852 (eksik `.rc.txt`), S-853 (WASM FOR EACH F64 / SET anlık görüntüsü). Açık gerileme Codex G7: S-670 testi (`CLAUDE_TO_CODEX_20261229_G7_S670.md`) |
| G3 | KISMEN / S-347 ve S-854 tamam, S-865 kayıt güncellemesi bekliyor | S-347 kapanış kanıtı 10/10 + 4/4 PASS. S-854 ana fikstürü MIR/x64/JS/WASM karakter karakter eşit, rc=0; resmi BIGF/BIGD pozitif/negatif hücreleri 8/8 PASS. S-865 BALL ortak pozitif/negatif hücreleri 8/8 PASS; Claude'un SORUN_TAKIP güncellemesi bekleniyor. (`CODEX_G3_S854_WASM_KIND_RECHECK_20261230.md`) |
| G5 | KISMEN / S-501 katalog kapsamı tamam | S-501 ortak tanı normalizasyonu, runtime yerelleştirmesi ve kaynak-katalog kapsamı tamamlandı; 252/252 kod, 10/10 S-501 matrisi, 23/23 tanı sözleşmesi PASS. Eski hata-kataloğu koşucusu NativeCommandError/ASCII fallback beklentisiyle güncel sözleşmeyle uyumsuz; test değiştirilmedi (`CODEX_G5_S501_UTF8_RECHECK_20261230.md`) |

### İlerleme — G3 (WASM), Claude, 2026-12-29 12:50 (aday a20e)
- **YAPILDI:** S-216, S-252, S-253, S-254, S-255, S-310, S-344, S-345, S-346, S-418, S-419, S-420, S-421, S-422, S-423, S-424, S-427, S-428, S-429, S-150, S-481.
- **Bu grupta bulunup düzeltildi:** S-855 (WASM `STR(metin)`/`STR(nesne)` adres yazıyordu), S-856 (MIR `BIGINIT` türü hep BIGFLOAT), S-857 (UCASE/LCASE: MIR UTF-8'i bozuyordu, JS/WASM Unicode; kanonik davranış ASCII).
- **KISMEN:** S-347. Kullanılmayan `ux` içe aktarmaları ayıklandı; `uxwasmrt` için yardımcı işlevlerin ayıklanması ya da sunucu içe aktarması gerekiyor.
- **AÇIK:** S-854 (BIGF/BIGD/BALL JS ve WASM'da F64 duyarlığında; BigInt tabanlı ortak çalışma zamanı gerekiyor; JS yarısı Codex).
- Testler: `tests/kv_kapanis/s150_*`, `s216_*` … `s857_*` (toplam 22 yeni test), `tests/wasm_yonlendirme/s310_*`.

### İlerleme — G5 (istisna / çalışma anı hataları), Claude, 2026-12-29 akşam (aday a20p, çalışma zamanı claude_s301b)
- **S-301 YAPILDI:** TRY artık dört motorda (MIR/x64/JS/WASM) dizi sınırı, sıfıra bölme, MOD ve NOTHING nesne hatalarını yakalıyor. Yakalanan hata `Code=1099`, `Kind=RUNTIME` ve asıl iletiyi taşıyor; rutinden çağırana geçiyor, iç FINALLY çalışıyor. TRY dışındaki hata TRY yokmuş gibi bitiyor. Testler: `s301_try_calisma_hatasi`, `s301_try_hata_alanlari`.
- **S-439 YAPILDI:** x64 sıfıra bölmede rutinden sessizce 2 döndürüyordu; artık ileti yazıp rc 1 ile bitiyor. WASM'da makine tuzağı iletisinin yerini ortak ileti aldı.
- Yan düzeltme: JS'te `__mir_exc_info_*` alanları program genelinde tutuluyor. Önceden rutinde atılan istisnanın Code/Message alanları çağıranın CATCH'inde kayboluyordu.
- **S-806:** yeni `SOURCE` alanı (11) eklendi; `e.Source` = istisnayı atan satırın metni. Ölçüm sürüyor.
- anahtar_kapsam: S-836 ile kaldırılan işleçlerin 98 eski olumlu testi olumsuz teste çevrildi. Eski beklentiler `tests/anahtar_kapsam/eski_beklenti_s836/` altında; READONLY/IMMUTABLE ihlali rc 11 bekliyor.
- Sırada: S-308 (JOIN'deki görev hatası TRY ile), S-309, S-438 (ortak çıkış kodu), S-501 (Türkçe tanı metinleri).

- 2026-12-29 akşam: G5 tamamlandı; yalnız S-501 kaldı.
  - Kapanan kayıtlar: S-301, S-806, S-308, S-309, S-438 ve S-439. Test aracı bulgusu S-858 olarak kaydedildi.
  - Aday `uxb_claude_a20u`, çalışma zamanı `build/runtime/claude_s308`. Regresyonda düşen yok: kv_kapanis, dosya_tutamaci, oop_parity, claude_kayit, declare_siki, iterators, typed_task_routines; task_model'de yalnız `iso_task_file_open` (araç sınırı) açık; anahtar_kapsam'da düşen 30 test düzeltildi.
  - GitHub yedeği c12923cc.
  - S-501 (Türkçe tanı metinleri) ayrı bir iş olarak sırada.

### İlerleme — G6 (üreteçler / yineleyiciler), Claude, 2026-12-30 (aday a21w)
- **S-791 YAPILDI:** üreteçler (`AS STREAM OF T` + `YIELD`) dört motorda. Tek tüketim (`UXB_STREAM_CONSUMED`), `CLOSE()`/EXIT DO/RETURN askıdaki FINALLY'yi çalıştırır, YIELD SELECT CASE / TRY gövdesi / FOR EACH / DO EACH içinde, yerel dizi ve TYPE kaydı yerelleri. Bilerek kalan tanılı retler: CATCH/FINALLY/LOCK içinde YIELD, ilk değerli yerel dizi (S-551 bekler), DIM SHARED/STATIC yereli.
- **D6 uygulandı:** STREAM/IIterator üzerinde FOR EACH → `UXB_STREAM_FOR_EACH_UNBOUNDED`; yalnız DO EACH.
- **Bu grupta bulunup düzeltildi:** S-861 (çok boyutlu alan dizisine atama; güncel ürün motoru yeniden ölçümü 12/12 PASS), S-862 (sınıf alanları arası kayıt kopyası), S-863 (alan sayaçlı FOR, yeni geçiş `semantic_field_for_counter.fbs`), S-864 (alan listesinden LISTGET tipi). AST yorumlayıcısı ve eski AST-x64 sonuçları S-803 dondurulmuş kapsamındadır.
- Testler: `tests/kv_kapanis/s791_*` (9), `s388_*` (5), `s862_*`, `s863_*`, `s864_*` — dört motorda geçti.
- Sırada: S-551 dizi değişmezleri (L1–L13), D30 TAKE/BREAK/CANCEL yüzeyi (Codex'e sorulacak).

### İlerleme — G6 sonu + G9 (OOP), Claude, 2026-12-30 öğleden sonra (aday a22g)
- G6 tamamlandı: S-861 (çok boyutlu alan dizisi), S-551 (dizi sabiti `{..}`; LIST/SET/DICT/TUPLE sabitleri zaten çalışıyordu) YAPILDI.
- G9 YAPILDI: S-230 + S-235 (sınıf tipli alan = başvuru; `a.m.guc` okuma/yazma), S-234 (x64 F64 alana tamsayı yazımı), S-335 (yeniden ölçüm), S-378 (sınıf dışı ret + özel MAGIC yöntemi), S-411 (otomatik PROPERTY = gerçek alan), S-556 (arayüz mirası).
- G9 açık: S-560 kurucu aşırı yükleme (ön uç indirgemesi tasarlandı: gizli `__UXB_CTOR_<sınıf>_<n>` yöntemi + `NEW` için arite seçimi; yöntem aşırı yüklemesi de yok, `duplicate member name`), S-414 (RESTRICTED erişim denetimi), S-557 (iç içe sınıf), S-558 (sınıf CONST), S-559 (arayüzde varsayılan gövde), S-375 (yalnız AST, donduruldu), S-555 çoklu kalıtım (tasarım kayıtlı), S-587…S-595, S-811, S-314, S-354.
- Codex'e: `ai_koordinasyon/CLAUDE_TO_CODEX_AKIS_TAKE_BREAK_CANCEL_20261230.md` (akış TAKE/BREAK/CANCEL yüzey önerisi, yanıt bekleniyor).

### İlerleme — G9, Claude, 2026-12-30 akşam
- YAPILDI: S-558 (sınıf CONST), S-559 (arayüz varsayılan gövde).
- S-560 kurucu aşırı yüklemesi: tek sınıf + NEW + READONLY dört motorda geçti (a22m); taban zinciri (SUPER / türetme) uygulanıyor.
- S-414 RESTRICTED: KARAR-BEKLIYOR, Codex'e `CLAUDE_TO_CODEX_RESTRICTED_S414_20261230.md` (öneri A: MODULE/NAMESPACE bloğu, yoksa kaynak dosya).

### İlerleme — G10 (sayı aileleri), Claude, 2026-12-31 (aday a24f)
- YAPILDI (yeniden ölçüm + kanıt testi, dört motor): S-291, S-435, S-085, S-078. Testler `tests/kv_kapanis/s291_*`, `s435_*`, `s085_*`.
- Yeni bulgu S-878 (grubun ilk işi): F80 dört motorda sessizce F64, F128 hiçbir motorda bağlı değil; S-424 kapanışı duyarlığı sınamamıştı. S-387 ve S-495 buna bağlı. Öneri ve iş bölümü: `ai_koordinasyon/CLAUDE_TO_CODEX_20261231_S878_F80_F128.md`.
- Codex'in: S-365, S-352 (RATIONAL).
- Açık: S-079 kalanları (S-091, S-092).

### İlerleme — G11 (FFI, bellek, işaretçi), Claude, 2026-12-31 (aday a24x, çalışma zamanı claude_s317)
- YAPILDI: S-273 (F64 yuvasına tamsayı), S-380 (mutlak DLL yolu), S-330 (`@x`, bileşik bit atama, AND=/INC adım retleri), S-316 (STRPTR geri yazım), S-355 (`DECLARE ... LIB`).
- KISMEN: S-317 (x64 NATIVE adres denetimi; kayıklıklı DLL adresi açık), S-491 (aynı adres aynı tutamaç, tutamaca POKE reddi; sağlayıcı işlemi açık), S-391 (`ADDR` var; `PTR TO T` açık), S-076, S-056.
- KARAR: S-113 (`PTR TO T` eleman adımlı aritmetik).
- AÇIK: S-546 (MIR kayıt dizisine bayt tamponu; plan kayıtta), S-358 (CODEPTR yorumlayıcı/JS/WASM), S-272 (IMPORT(C/CPP/ASM) derleme), S-315, S-357, S-094.

### G10 güncellemesi — 2026-12-31 — S-854/S-865/S-879 kapanışı
- S-854 ve S-865 dört motor kabul kanıtıyla tamamlandı.
- S-879 BIGF/BIGD/BALL duyarlık ekleri, x64 eşliği ve dört motor negatif kapılarıyla YAPILDI. Ayrıntı: `ai_koordinasyon/CLAIM_CODEX_20261231_S879_JS_WASM_PRECISION.md`.

### Codex ortak ölçüm güncellemesi — 2026-12-31
- **S-878 alt kapsamı:** mevcut beş `s878_*` kabul fixture’ı MIR/JS/WASM 15/15 ve x64 5/5 PASS; toplam ürün motoru matrisi 20/20. Claude testleri değiştirilmedi. S-878 genel kaydı, NaN karşılaştırması ve ham bellek düzeni gibi kayıtlı sınırlar nedeniyle bütünüyle kapanmış sayılmıyor.
- **S-408 alt kapsamı:** `s245_s408_i64_u64_bigint` ve negatif eşiği MIR/JS/WASM 6/6 PASS. F80/F128/BIG ailesi kapsamı ayrıca izleniyor.
- **S-113 ölçümü:** mevcut sekiz REF/managed-string fixture’ı MIR/x64/JS/WASM 32/32 PASS; bu kanıt pointer-stride kararını destekler, ancak kayıt dizisi ham tamponu gibi S-546/S-094 kapsamlarını kapatmaz.
- **G11 kararları:** S-113 pointee `SIZEOF(T)` adımı; S-414 MODULE/NAMESPACE, yoksa dosya sınırı; S-555 daha önce kabul edilen B seçeneği. Ayrıntı: `CODEX_TO_CLAUDE_20261231_G11_KARARLAR_VE_SIRA.md`.
