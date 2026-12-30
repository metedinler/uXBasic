# Uygulayıcı ChatGPT / Claude için kod emirleri (15. tur)

## Emir 15-1 — S-034 dallanma hedefi tam sayı aralığı (artımlı yama)
**Dosyalar:** `src/semantic/mir_verifier.fbs` ve `src/mir/verify/mir_verify_control_flow.fbs`.

1. Önce mevcut iki `TryParseInt` yordamını 28 Ekim kaynağıyla karşılaştır. Yama zaten uygulanmışsa ikinci kez uygulama.
2. `yamalar/S034_MIR_BRANCH_I32_GUARD.patch` dosyasını güncel çalışma ağacına uygula veya eşdeğer semantik düzeltmeyi taşı.
3. `2147483647`/`-2147483648` sınırları, `+1`, `0001`, `2147483648`, `-2147483649`, `4294967296`, `-4294967296`, rakam olmayan hedefleri negatif/pozitif vektörlere ekle. Geçerli parse hedef bloku yoksa yine normal "block not found" vermeli.
4. Bu dar değişiklik **S-034'ü tamamen kapatmaz**. Sadece iki farklı doğrulayıcıda range-wrap riski azaltılır.

## Emir 15-2 — S-034 çelişen doğrulayıcı tablolarını birleştir
**Dosyalar:** `src/mir/mir_registry.fbs`, `src/semantic/mir_verification_gate.fbs`, `src/semantic/mir_verifier.fbs`, `src/mir/verify/{mir_verify_blocks,mir_verify_operands,mir_verify_memory,mir_verify_types,mir_verify_no_unknown}.fbs`.

- `MIR_MEMORY_LOAD`: Step4 Operands `1`, Step4 Memory `3` bekliyor; bu birleştirilmeden dormant set'i mandatory gate'e bağlama.
- Boş blok warning/hata derecesini tekleştir. Sonlandırıcı zorunluluğu CFG düşüş kurallarına uygun olmalı.
- Tek `opcode->operand-role/type/width` registry; tekrar edici `Select Case` tabloları kaldır/delege edilir.
- Token alt dizisiyle `TYPE_UNKNOWN` araması operand-kind aware yapılır; geçerli literal metin keyfi yasaklanmaz.
- Çözümü tüm motorlara **tek zorunlu doğrulama sonucu** olarak bağla, ayrı S-034 kod tanısıyla.

## Emir 15-3 — S-031 iterator sözleşmesini bağla
**Dosyalar:** `src/common/iterator_contract.fbs`, `src/semantic/iterator_lowering.fbs`, `src/semantic/mir_lower_stmt_core_split.fbs`.

- Önce beş özel lowering yolunun gözlenen semantiğini kilitle, snapshot/live ve Unicode indeksini bozmadan bir `IteratorBinding` sözleşmesi tanımla.
- `FOR EACH` geçici kopyasının yaşamını `RETURN`, `THROW`, `EXIT`, görev iptaline taşı. Bu, S-030 owner ve S-134 managed ömrüyle ilişkilidir.
- Genel OBJECT/MAGIC iteratör için sağlayıcı yoksa net ret; ikinci bir runtime icat etme.
- Gerekmediği sürece MIR opcode ekleme. Eklenirse registry/JSON/native/JS/WASM paketini **atomik tasarım** olarak ele al.

## Emir 15-4 — Bellek ve kapsam denetimi
**Dosyalar:** `src/common/memory_ref.fbs`, `array_memory_ref.fbs`, `src/semantic/mir_type_layout_bridge.fbs`, ilgili AST/native erişim modülleri.

- S-036'nın 2026-09-14 ilk tanısını değil aynı kaydın **sonraki kapanışlarını** baz al. `rawData` ve dizi pointer aritmetiği zaten yapılmış; eski işi yeniden yazma.
- F80 için 10 byte yük/16 stride, U64 taşma, owner-generation ve 24-byte ilk boyut descriptor gerekliliklerini beraber çöz.
- MemoryRef `NATIVE` ham adres ile `VIRTUAL` seçmeli alanı birbirine dönüştürmesin.

## Emir 15-5 — Koordinasyon durumları ve sonraki S kuyrukları
- `SORUN_TAKIP.md` gövdesi değişmeden, rapor/indeks üreten araçta son tarihli doğrulama kaydı ve ayrı geçmiş kaydı tut.
- S-118 çift kimliğini karar almadan yeniden numaralandırma.
- `05_S057_S118_SIRALI_ACIK_ENVANTER.csv` yeni çözüm kuyruğudur; en küçük gerçek açık S'den ilerle.
- Kapanmış S-288/S-105/S-223'ü yeniden açma. `DECLARE` kullanımı teşvik, zorunlu değil. `OF SHADOW` ayrı karar.

## Rapor teslim şablonu
Her emir için yalnız `S`, `işlev/dosya`, `kök neden`, `değişen tasarım invariantı`, `kod değişikliği özeti`, `çakışan/bağlı S`, `kalan kapsam`, `son durum` alanları; ham büyük test loglarını kullanıcıya paketleme. Kod başarısızlığı varsa gerçek hata metnini sakla, PASS'a çevirme.
