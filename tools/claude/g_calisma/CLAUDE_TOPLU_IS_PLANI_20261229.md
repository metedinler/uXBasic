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
| G4 | JS eşitliği | O | S-215, S-245, S-408, S-436, S-249, S-432, S-341, S-343, S-363, S-289 |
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
