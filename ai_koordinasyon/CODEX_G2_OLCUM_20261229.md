# Codex G2 dil yüzeyi ölçümü — 2026-12-29

- Aday: `bin/uxb_codex_g1_s377_final.exe`
- Runtime: `build/runtime/codex_g0_s135`
- Test arayüzü raporları:
  - `reports/test_arayuzu/20261229_181614_450793ce5a.json` (`s326`, MIR)
  - `reports/test_arayuzu/20261229_181724_580fd9fb04.json` (`s326`, x64)
  - `reports/test_arayuzu/20261229_181928_716f4c532c.json` (`s303`, MIR/x64)

Ölçümler:

- S-326 `s326_dim_sabit_ifade`: MIR/x64 PASS, çıktı `3 9 1 8 7`.
- S-303 `s303_input_dosya_sayi`: MIR/x64 PASS, çıktılar `42 2.5 -7` ve `2 -2 1000`.

JS/WASM tamamlayıcı ölçümleri:

- S-326 JS: `reports/test_arayuzu/20261229_182039_5bdf8caa3f.json`, çıktı `3 9 1 8 7`; WASM `reports/g2_s326_wasm/p.wasm` + `run_wasm.js`, aynı çıktı.
- S-303 JS: `reports/test_arayuzu/20261229_182247_49f94f339a.json`, aynı iki satır; WASM `reports/g2_s303_wasm/p.wasm` + `run_wasm.js`, aynı çıktı.
- S-327 negatif `s327_blok_yorum_kapanmaz_hata`: MIR/JS/x64/WASM **4/4 PASS**, `rc=2`, ortak `UXB_BLOCK_COMMENT_UNTERMINATED` lexer tanısı. Raporlar: `20261229_182346_220fb5e116.json`, `20261229_182400_033c885803.json`, `20261229_182416_af831814ca.json`.

Hazır G0 yeniden-ölçüm hücrelerinin G2 dil yüzeyi karşılıkları (mutlak runtime yolu ve sıralı koşu ile):

- S-172, S-174, S-178, S-182, S-184, S-185, S-188, S-189: **32/32 PASS** (her kayıt MIR/x64/JS/WASM).
- Raporlar sırasıyla: `20261229_182659_72678bd2b2.json` (S-172 MIR/JS/WASM; x64 yeniden ölçüm `20261229_182907_d5da9e5dd2.json`), `20261229_183007_5c33b5795c.json`, `20261229_183033_f4d197e0e8.json`, `20261229_183100_5931648d9c.json`, `20261229_183135_c6e23f2745.json`, `20261229_183200_65f3b83da1.json`, `20261229_183232_e0ab182964.json`, `20261229_183300_dbd16b4ac6.json`.
- Paralel ilk denemede x64'in `import library missing` sonucu çıktı; bu bir kaynak/test başarısızlığı değil, göreli runtime yolu ve eşzamanlı x64 build çakışmasıydı. Mutlak runtime yolu ile tekil yeniden koşuda S-172 dahil tüm x64 hücreleri geçti.

S-362 dosya deyimleri paketi:

- `s362_write_line_input`, `s362_write_konsol`, `s362_kill_try_yakalar`, `s362_dosya_deyimleri`, `s362_dir`: **20/20 PASS**, dört motorda aynı olumlu çıktılar.
- `s362_kill_olmayan_hata`: **4/4 PASS**, beklenen `UXB_FILE_KILL` runtime tanısı (MIR rc=13, diğerleri rc=1).
- `s362_dir_metin_degil_hata`: **4/4 PASS**, beklenen ortak `DIR takes the file pattern as text` tanısı (rc=11).
- S-362 toplamı: **28/28 motor hücresi PASS**. Raporlar: `20261229_183440_f401fde820.json`, `20261229_183504_fbd00c5a98.json`, `20261229_183529_7d060f7c1a.json`, `20261229_183552_b166f1eca9.json`, `20261229_183619_a5bf2ae478.json`, `20261229_183629_eaa3f0acce.json`, `20261229_183658_7945e34264.json`.

S-385 ERASE paketi:

- `s385_erase`: **4/4 PASS**, dört motorda aynı dizi ve sonuç çıktısı.
- `s385_erase_sonra_erisim_hata`, `s385_erase_dizi_degil_hata`, `s385_erase_cok_boyut_hata`: **12/12 PASS**, beklenen erişim/target/çok-boyut tanıları.
- S-385 toplamı: **16/16 motor hücresi PASS**. Raporlar: `20261229_183759_eebb3658c1.json`, `20261229_183824_801bee732a.json`, `20261229_183832_692f3e13bf.json`, `20261229_183839_7850430dc8.json`.

Diğer hazır G2 dosya hücreleri:

- S-434 `s434_open_try_yakalar` ve `s434_open_olmayan_hata`: **8/8 PASS**; negatifte ortak `UXB_FILE_OPEN` tanısı.
- S-494 `s494_inputf`: **4/4 PASS**, çıktı dört motorda `ilk / ikinci / 2`.
- S-550 `s550_data_read_restore`: **4/4 PASS**, çıktı dört motorda `10 20 10 20`.
- Bu alt paket toplamı: **16/16 motor hücresi PASS**. Raporlar: `20261229_183955_284c7e85b8.json`, `20261229_184022_f241190404.json`, `20261229_184101_b8b7eadc72.json`, `20261229_184256_7a178e7cf2.json`.

S-328 olumlu yüzey fikstürü `s327_blok_yorum.uxb`: blok yorum ve satır başı `? ifade` kısayolu MIR/x64/JS/WASM’da aynı çıktı (`1`, `5`, `bes`, `3`, `ard`, `son`) ile **4/4 PASS**. Rapor: `reports/test_arayuzu/20261229_184827_87984e8b6e.json`.

Bu dosya G2’nin yalnızca mevcut hazır fikstür alt kümesini kanıtlar; S-172, S-174, S-178, S-182, S-184, S-185, S-188, S-189, S-328, S-385, S-362, S-434, S-494 ve S-550 için tam kapsam kapanışı değildir.
