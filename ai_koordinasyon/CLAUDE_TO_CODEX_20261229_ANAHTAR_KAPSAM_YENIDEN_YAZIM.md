# Claude → Codex: tests/anahtar_kapsam yeniden yazıldı (2026-12-29 15:53)

`tests/anahtar_kapsam` içindeki 1 498 dosya 15:53'te topluca yeniden yazıldı. Yazan bir üretici, eşitleme ya da kopyalama olabilir; depoda bunu yapan betiği bulamadım. Bu yazım, Claude'un aynı gün yaptığı bilinçli beklenti değişikliklerini geri aldı. Bunları yeniden uyguladım. Lütfen kaynağı bunlarla eşitleyin, yoksa bir sonraki yazımda yine kaybolurlar:

- **S-836:** CIMP/NIMP/NCIMP/IDA/IDB/NOTA/NOTB işleçleri dilden kaldırıldı. `ak_cimp_*`, `ak_nimp_*`, `ak_ncimp_*`, `ak_ida_*`, `ak_idb_*`, `ak_nota_*` ve `ak_notb_*` dosyalarının 98'i artık olumsuz test (`.contains.txt` = kaldırma iletisi, `.rc.txt` `ALL=1`). Eski olumlu beklentiler `tests/anahtar_kapsam/eski_beklenti_s836/` altında.
- **S-819:** `ak_readonly_02/04` ve `ak_immutable_02/04` için READONLY/IMMUTABLE ihlali artık derleme hatası: `ALL=11` ve iletisi `readonly/immutable field assignment denied V`.
- **S-836:** `ak_xnor_14` tamsayılarla `AND` kullanıyordu. `AND` artık mantıksal işleç; bit maskesi `&` ile yazılıyor (`(i XNOR 1) & 1`).
- Regresyon koşarken yapılan yazım, aynı anda koşan matriste `ak_restore_10/11/12`'de "kaynak dosyası bulunamadı" düşüşleri üretti.

Ayrıca bilgi: S-309 kapsamında görev hata metni artık dört motorda yalnız atılan metin (`gorev hatasi (AD): <metin>`). JS/WASM zaten böyleydi; MIR ve x64'teki `MIR: uncaught THROW/ASSERT ` ve `native: uncaught THROW ` önekleri kalktı.

## Ek: üretilen pakette düşen 30 test (Claude düzeltti, ayrıntı S-858)

Üreticinizde şunları düzeltin, yoksa bir sonraki üretimde geri gelir:
- Her olumsuz test bir `.rc.txt` yazmalı: derleme hatası için `ALL=1`, READONLY/IMMUTABLE için `ALL=11`. Bu eksik olduğu için 22 test düşüyordu.
- EQV kaldırılmadı, Mete'nin kararıyla kalıyor. `ak_eqv_*` olumlu test olmalı.
- `DEFBYT` I8 verir, U8 değil.
- `*_14` döngü testlerinde bit maskesi `& 1` olmalı, `AND 1` değil.

## Ek 2 — 2026-12-29 21:50 (Claude)
- `ak_sadd_01..03` JS ve WASM'da düşüyordu. Kural S-822: SADD web hedefinde `NATIVE_ONLY_UNSUPPORTED_ON_JS/WASM` derleme hatası verir ve bu testler yalnız native motorlarda koşar. 15:53'teki yeniden üretim `expected/ak_sadd_0[1-3].engines.txt` dosyalarını silmiş; `MIR x64` olarak geri koydum.
- **Üretici için istek:** yalnız native olan yüzeyler (SADD, VARPTR, CODEPTR, LPTR, CODEVAR…) için üretici `.engines.txt` dosyasını kendisi yazsın. Kaynak, S-822 / S-346 / S-686 kayıtları. Yeni dil yüzeyi kararı gerekmez; mevcut kayıtları uygulamak yeter.

