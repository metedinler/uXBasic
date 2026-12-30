# S-034 — Çift doğrulayıcıdan tek sözleşmeye, küçük uygulanabilir yama

## Doğrudan kaynak kök nedenleri
- `src/semantic/mir_verification_gate.fbs::UXBMIRMandatoryGate` zaten builder/storage/`UXBMIRVerifyModule` zincirini çalıştırıyor. Temel verifier (`src/semantic/mir_verifier.fbs`) **boş bloğu uyarı** olarak kaydediyor; `src/mir/verify/mir_verify_blocks.fbs` **hata** sayıyor.
- `src/mir/verify/mir_verify_operands.fbs::UXBMIRStep4ExpectedOperandCount` `MIR_MEMORY_LOAD` için yalnız **1** asgari operand beklerken `mir_verify_memory.fbs` **3** alan istiyor. `MIR_MEMORY_STORE` için asgari **1** varken bellek verifier'ı **4** istiyor. Çelişik tabloları aynı derleme kapısına bağlamak doğrudan risklidir.
- `mir_verify_types.fbs` ve `mir_verify_no_unknown.fbs` token metninde `TYPE_UNKNOWN`, `TYPE_ERROR`, `LAYOUT_MISSING` alt dizelerini arıyor. Bu, bir STRING sabitinin metni/harici simge adı ile gerçek tip tanımsızlığını karıştırabilir; **önce operand-kind üzerinden sınırla**.
- `mir_verifier.fbs::UXBMIRVerifyTryParseInt` ve `mir_verify_control_flow.fbs::UXBMIRStep4TryParseInt` yalnız rakam biçimini denetleyip sonra `Val(t)` sonucu I32'ye koyuyor. `2147483648`, `4294967296` ve negatif taşmalar geçerli I32 blok kimliğiyle çakışabilir.

## Bu turda yeni kod önerisi
`yamalar/S034_MIR_BRANCH_I32_GUARD.patch` **iki ayrı yordamı** signed-I32 aralık denetimiyle güçlendirir. `-2147483648` ve `2147483647` geçerli sözdizimsel sayıdır (blok kimliği negatif olabilir mi, o ayrıca CFG kuralıdır); iki sınır dışı değer reddedilir. Başındaki sıfırlar, `+` ve `-` kabul edilir. Aralık denetiminden sonra `Val` dönüşümü 2^53 altı olduğu için sayısal hassasiyet kaybı yaratmaz.

## Uygulayıcının ana onarım görevi (büyük otomatik wiring YAPMA)
1. Kanonik opcode doğrulama metadata kaynağı `src/mir/mir_registry.fbs` olsun. `UXBMIRStep4ExpectedOperandCount` ikinci, farklı kayıt tablosu olarak kalmasın. Her opcode için `min/max operandCount`, operand rolü, result/type gerekliliği, target support ve fail-close tek tanımdan türetilsin.
2. `UXBMIRVerifyModule` altına tek `VerifyInstructionByRegistry` yönlendiricisi ekle. CFG/simge/table/operand sınırı, bellek width, tip ve CALL hedefini burada **gerçek operand rolüne göre** denetle. Step-4 yardımcılarını gerekiyorsa delegasyonla kullan; tümünü körlemesine çağırma.
3. Boş blok: yürütülebilir koda bağlı olmayan/yeni oluşturulan blok ile unreachable blok farklı olabilir. Derleyicinin gerçek CFG kapanış politikasını belirlemeden `empty => hard error` yapma; son blok terminator kontrolünü gerçek fallthrough kuralıyla uzlaştır.
4. `--mir-verify`, normal derleme, MIR JSON import/export ve tüm backend girişleri tek kanonik sonuç/diagnostics nesnesi kullansın. `UXBMIRMandatoryGate` fail/pass kararı biricik olsun; backend ek doğrulaması hedefe özgü bağımsız bir tanı katmanı olabilir, aynı kural için ikinci pass/fail üretmesin.
5. Ayrı Step-4 yordamlarında aynı check bulunuyorsa gereksiz ikinci yolu kaldır veya delege et. Parser/AST doğru diye MIR'ı bypass etme.

## Negatif / pozitif ölçütler
- `JMP 2147483648`, `JMP 4294967296`, `JMP -2147483649`, rakam olmayan blok hedefi hata.
- `JMP 0000000001` I32 olarak 1 (blok 1 varsa); `JMP -2147483648` parse açısından geçerli ama hedef yoksa normal blok-bulunamadı hatası.
- `MEMORY_LOAD(AUTO,addr,4)` uygun operand dizilimi; alanlar eksikse registry tabanlı hata.
- `CALL` hedefi boşsa isim bazlı tanı; geçerli kullanıcı işlevinin CALL hedefi ve built-in hedefi karıştırılmamalı.
- `"TYPE_UNKNOWN"` içeren gerçek string literal, metadata'da gerçekten bilinmeyen tip yoksa sadece alt-dizi eşleşmesi nedeniyle reddedilmemeli.
- JSON'dan gelen MIR ile normal derlemeden gelen MIR aynı invariant'ları sağlamalı.

**Durum:** Patch incelemeye hazır; kapsamın tamamı S-034 adına kapatılmış değildir.
