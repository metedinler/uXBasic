# Önişlemcide "görevi olmayan" 64 yönerge: karar belgesi — 2026-10-24 (Claude, S-672)

**Mete'nin ilkesi (2026-10-24):** "Önişlemci komutlarında görevi olmayan komut olmamalı."

## Durum (ölçülmüş)

Önişlemcinin tanıdığı 124 yönergeden:

| Durum | Sayı | Anlamı |
|---|---|---|
| OK | 55 | Etkisi gözlendi |
| KISMI | 3 | Bir kısmı çalışıyor (`EVAL`, `IF`, `ASSERT_META`: yalnız basit koşul) |
| **KAYIT** | **64** | Kabul edilir ve önişlemci sonuç kaydına yazılır, **çıktıyı değiştirmez** |
| EKSIK | 0 | (`%%NEXTMETA` ve `%%UNTILMETA` 24 Ekim'de çalışır hâle geldi, S-669) |

"KAYIT" demek: yönergeyi yazarsınız, derleyici itiraz etmez, ama adının vaat ettiği iş yapılmaz. Örnek: `%%ASSET_COPY "a.png", "b.png"`
dosyayı kopyalamaz; `%%WARN_META "uyarı"` terminale yazmaz; `%%EXPANDLIMIT 5` döngü sınırını değiştirmez (sınır hep 100 000).
Kullanıcı için en kötü yanı: hata vermediği için "çalışıyor" sanılır.

## Seçenekler

* **A — Hepsini işlevlendir.** Her yönerge adına yaraşan işi yapsın. En doğru ama en büyük iş: aşağıdaki gruplardan C ve D
  "web paketi üreticisi"nin (`uxb jsw --emit-browser`) tüketim tarafını yazmayı gerektirir.
* **B — İşlevsizleri listeden çıkar.** Etkisi olmayan yönergeler `META_UNKNOWN_DIRECTIVE` olur. En küçük iş; eski kaynakları
  kırar ve tasarımda vaat edilen bazı özellikler (web paketi bildirimleri) kaybolur.
* **C — Karma (önerim).** Gruplara göre karar: tanı/yol komutlarını (grup 1–2) hemen işlevlendir; web paketi bildirimlerini
  (grup 3–4) tüketici tarafı yazılana kadar listeden çıkarma; etkisini tarif edemediklerimizi (grup 5) çıkar.

## Gruplar ve öneri

| # | Grup | Yönergeler | Bugün | Öneri | Boyut |
|---|---|---|---|---|---|
| 1 | Tanı | `WARN_META`, `INFOMETA`, `DEPRECATED`, `EXPANDLIMIT` | Tanı listesine yazar; terminalde görünmez, sınır uygulanmaz | Terminale uyarı/bilgi yazsın; `DEPRECATED` kullanımda uyarsın; `EXPANDLIMIT` döngü sınırını uygulasın | Küçük |
| 2 | Yol ve dosya | `PATH_ALIAS`, `OUTDIR`, `ASSET_ROOT`, `ASSET_COPY`, `ASSET_FILE`, `ASSET_IMAGE`, `ASSET_AUDIO`, `ASSET_REQUIRE`, `COPY_DIR`, `LICENSEFILE` | Varlık listesine yazar; kopyalamaz, `INCLUDE` yol takma adını kullanmaz | `INCLUDE` `PATH_ALIAS`'ı kullansın; web paketi çıktısında varlıklar gerçekten kopyalansın; `OUTDIR` paket klasörünü belirlesin | Orta |
| 3 | Web paketi bildirimleri | `BUNDLE_NAME/VERSION/ID`, `AUTHOR`, `LICENSE`, `BUILD_ID`, `SANDBOX_ROOT`, `BROWSER_ENTRY`, `SCRIPT_ENTRY`, `STYLE_ENTRY`, `DATA_JSON`, `CSP`, `SECURITY_NOTE`, `CAPABILITY`, `EXPORT_BASIC`, `API_ENDPOINT`, `ROUTE`, `HOST_IMPORT`, `FEATURE`, `TEST_EXPECT`, `DOC`, `GEN_FILE`, `MANIFEST_SET`, `MANIFEST_REQUIRE`, `JSON_SET` | Kayda yazar; üretilen tarayıcı paketine (`manifest`, HTML) girmez (S-283) | `jsw --emit-browser` bunları `manifest.json`'a ve HTML'e (`CSP` meta etiketi, giriş dosyası adları) yazsın | Büyük |
| 4 | Ham blok ve şablon | `WAT_BEGIN/END`, `WAT_EXPORT`, `WAT_FUNC_BEGIN/END`, `JSON_BEGIN/END`, `JSON_ARRAY_BEGIN/END`, `MD_BEGIN/END`, `SECTION/ENDSECTION`, `TEMPLATE`, `TEMPLATE_BEGIN/END/USE`, `EMITNOTE`, `MD_SAFE`, `MD_CSS` | Bloğu kaydeder; ilgili çıktıya girmez / şablon yerine konmaz | Her blok kendi çıktı dosyasına (`.wat`, `.json`, `.md`) yazılsın; `TEMPLATE_USE` gövdeyi yerine koysun | Büyük |
| 5 | Etkisi tarif edilemeyen | `SOURCE_MAP`, `MINIFY`, `FINGERPRINT_ASSETS`, `NOZEROVARS`, `SECSTACK` | Yalnız makro kurar / kaydeder | Gerçek bir etki tasarlanamıyorsa listeden çıkar (`MINIFY` ve `FINGERPRINT_ASSETS` web paketinde anlamlıdır: grup 3 ile birlikte yapılabilir) | Karar |

## Neye ihtiyacım var

Tek karar: **A, B ya da C?** Varsayılan (Mete 2026-10-16 "varsayılanları uygula"): **C**. C seçilirse sırayla: grup 1, grup 2, grup 5'in
çıkarılması; grup 3 ve 4 için ayrı bir web paketi tasarım belgesi (kılavuz 21. bölüm ile birlikte) yazılır.
Hiçbir kod değişikliği bu belgeye dayanılarak yapılmadı; kayıt S-672'dir (`KARAR-BEKLIYOR`).
