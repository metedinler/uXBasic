# G6 / S-861 ürün motoru yeniden ölçümü — 2026-12-30

S-861 test kaynakları ve beklenen sonuçlar değiştirilmeden güncel
`bin/uxb_claude_a22c.exe` ile `run_kv_kapanis_tests.ps1` kullanıldı.

Motor filtresi: `MIR,x64,JS,WASM`  
Testler: `s861_cok_boyut_sinir_neg`, `s861_sinif_cok_boyut_alan`,
`s861_type_cok_boyut_alan`

Sonuç: **12/12 PASS** (3 test × 4 ürün motoru).

Tam koşuda görülen AST yorumlayıcısı (`assign lhs must be ident...`) ve eski
AST-x64 (`dynamic field index`) hataları S-803 dondurulmuş kapsamındadır; ürün
motoru kabulüne dahil edilmedi ve testler değiştirilmedi.

SORUN_TAKIP.md S-861'i `YAPILDI` gösteriyor. Toplu iş planındaki G6 satırı bu
ölçümle güncellendi; G6'nın açık işleri S-551 ve ortak TAKE/BREAK/CANCEL
kararıdır.
