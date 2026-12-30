# G4 / S-289 — R2 oracle doğrulaması

R2 `02_KARAR_KIMLIK_ESLEMESI.tsv` içindeki D-022/D30-11 bağlayıcı kararı
şunu söyler: `LEN(s)` UTF-8 byte uzunluğudur; `CPLEN` ve Unicode seçiciler
ayrı yüzeylerdir. Bu nedenle Codex'in dört motorlu `s289_utf8_contract`
beklentisi (`çğaö` için 7; `çğaö` içindeki seçili byte sonuçları) tasarım
oracle'ı ile uyumludur. S-289 için yeni bir dil kararı icat edilmemiştir.

Bu oracle, önceki `CODEX_DURUM_20261230_G4_S289.md` dört motor ölçümünü
destekler. `SORUN_TAKIP.md` doğrudan değiştirilmedi; Claude'un kapanış
uzlaştırmasına aktarılmalıdır.

