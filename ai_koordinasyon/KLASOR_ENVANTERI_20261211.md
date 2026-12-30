# uxb klasör envanteri — 2026-12-11 (Claude)

Mete'nin isteği: "kullanılmayan ne klasörler varsa bana bildirilsin, ben gerekirse silerim; silinecek klasör ve alt klasörleri belirle."
**Bu belgedeki hiçbir şey silinmedi.** Silme kararı Mete'nindir.
Ölçüm tarihinde C: sürücüsünde 18,6 GB boş yer vardı. Ölçüm betiği: `scratchpad\canli\klasor_envanter.ps1` (klasör boyutu, dosya sayısı, son değişiklik).

## 1. En büyük yer: `build\` — 25,8 GB, 812 100 dosya

| Grup | Klasör | Boyut | Ne | Öneri |
|---|---:|---:|---|---|
| `build\<AA_GG_YYYY_SS_DD_ss>` ve `…_<ms>_p<PID>` | 10 501 | ≈14,1 GB | `--run-id` verilmeden yapılan her `run`/`bld` çağrısının çıktı klasörü. S-773 ile **artık oluşmuyor**: çıktılar kalıcı `build\son` klasörüne gidiyor, zaman damgası `build\calisma_gunlugu.tsv` dosyasına yazılıyor. | **SİLİNEBİLİR.** Yeniden üretilebilir; içindeki bilgi yalnız o anki derleme çıktısıdır. |
| `build\r2_filetypes_<GUID>`, `r2_header_policy_<GUID>`, `r2_each_static_<GUID>`, `r2_s424_…`, `r2_f80_storage_…`, `r2_wstring_each_…`, `r2_s061/s091/s086_…` | 144 | 5,6 GB | Test koşucularının geçici kökleri. Koşucular iş bitince bunları silmiyor (S-773 "Kalan"). | **SİLİNEBİLİR.** |
| `build\reports` | 1 | 2,4 GB | f80 ve başka denemelerin rapor çıktıları (son tarih 2026-12-07). | Mete karar versin. Kanıt değeri olan rapor var mı, bakılmalı. |
| `build\compilers` | 1 | 1,6 GB | Eski Claude/Codex aday derlemeleri (`claude_b1_20261119` …). | **TAŞINABİLİR/SİLİNEBİLİR.** Son doğrulanmış aday `bin\` altındadır. |
| `build\claude1_old_derlemeler` | 1 | 0,3 GB | Benim taşıdığım eski adaylar. | Kalıcı silme Mete'de (2026-10-27 kuralı). |
| `build\iterator_k*_candidate`, `zip_strict_candidate`, `staged_r2_candidate` … | ≈20 | ≈0,5 GB | Codex'in Aralık başı ara adayları. | Codex 13 Aralık'ta dönünce sorulsun; sonra silinebilir. |
| `build\compiler`, `build\scratch`, `build\test_outputs`, `build\source_tests` | 4 | ≈0,5 GB | Derleme betiklerinin çalışma klasörleri. | **KALSIN.** Betikler kullanıyor. |

## 2. Kökte yama klasörleri — uygulandı mı denetlenecek, sonra silinecek

Mete'nin kuralı: "daha önce yapılmış yamalar uygulanmışsa silinecek; uygulanmamışsa gerekliyse uygulanıp silinecek."
Her biri ayrı denetim ister: yamadaki dosyalar ile `src\` arasında fark var mı?

| Klasör | Tarih | İçerik |
|---|---|---|
| `uXBasic_PATCH1_Canonical_OOP_MIR_20260809` | 2026-08-09 | 21 dosya |
| `uXBasic_PATCH2_OOP_ABI_20260809` | 2026-08-09 | 21 dosya |
| `uXBasic_PATCH3_Memory_ABI_20260809` | 2026-08-09 | native, runtime, src (57 dosya) |
| `uXBasic_PATCH4_Array_Buffer_Collection_Memory_ABI_20260809` | 2026-08-09 | 32 dosya |
| `uXBasic_PATCH5_Iterator_Integration_Hardening_20260809` | 2026-08-09 | 25 dosya |
| `uXBasic_OOP_JS_WASM_MIR_Stage5_patch` | 2026-08-09 | src (11 dosya) |
| `uXBasic_OOP_MIR_X64_PATCH_Stage5` | — | boş |
| `UXB_TYPED_TASK_ROUTINES_REAL_20260728` | 2026-07-28 | overlay + APPLY_PATCH.md |
| `patches\UXB_MIR_FULL_JSON_V2_20260728` | 2026-07-28 | |
| `.patch_backup` | 2026-11-18 | 5 880 dosya, 60 MB. Yama öncesi yedekler. |
| `snippets` | 2026-05-30 | Eski kod parçaları (`array_index_lvalue_fix.fbs` …) |
| Kökteki `README_ABI10_*`, `README_UXB_00*`, `README_X64_*` … (≈50 dosya) | 2026-06/07 | Uygulanmış yamaların notları. `docs\eski_belgeler\yama_notlari\` altına **taşınmalı** (belge silinmez). |

## 3. Eski çıktı ve deneme klasörleri

Bunlar yeniden üretilebilir ve hiçbir kodda kullanılmıyor.

| Klasör | Boyut | Son değişiklik | Öneri |
|---|---:|---|---|
| `tmp` | 331 MB | 2026-12-11 | İçinde `codex_build_baseline` var. Codex dönünce sorulsun; kalanı silinebilir. |
| `test_results_asm` | 3 MB | 2026-06-15 | SİLİNEBİLİR |
| `out` | 1 MB | 2026-12-07 | SİLİNEBİLİR (`union_js`, `auto_int_web.*` deneme çıktıları) |
| `Snapshoots` | 87 MB | 2026-06-09 | Eski zip yedekleri. Mete karar versin. |
| `uxb\uxb` (iç içe) | 265 MB | 2026-12-10 | `build`, `reports`, `uxb_pck_book_yama_0*`. Bir aracın yanlış klasörde çalışmasıyla oluşmuş. İçeriği denetlenip silinebilir. |
| `uxotcc_dual_target`, `uxr_runner_package`, `UXB_010_UXPYTHON_SYSTEM` | <1 MB | 2026-06/07 | Eski paketler. Python sarmalayıcı denetiminde (sıradaki iş) bakılacak. |
| `_claude_kuyruk` | <1 MB | 2026-11-24 | Eski Claude iş kuyruğu. Arşiv değeri var, kalsın. |
| Boş klasörler: `backend\x64_ast` (boş), `backups`, `emirler`, `history`, `scripts`, `uXBasic_OOP_MIR_X64_PATCH_Stage5` | 0 | — | SİLİNEBİLİR |

## 4. Kullanılıyor — dokunulmaz

`src`, `tests`, `xtestx`, `tools`, `tool_py`, `docs`, `doc`, `ai_koordinasyon`, `bin`, `dist`, `runtime_ext`, `native`, `runtime`, `include`, `libsx`, `manifests`, `i18n`, `config`, `game`, `tekdosyaklsoru` (tek dosya ve RAG haritası), `.gitnexus`, `.git`, `.github`, `.claude`, `vscode-extension`, `release_assets`, `reports` (tek rapor yeri), `test_results`.

## 5. Tek rapor ve tek build kuralı (S-773 ile başladı)

- Derleyici çıktısı `build\son` klasörüne gider. Aynı anda çalışan ikinci derleme `son_2`'ye gider. Zaman damgası `build\calisma_gunlugu.tsv` dosyasında tutulur.
- Test sonuçları tek dosyada tutulur: `reports\test_sonuclari.jsonl`. Son durum `reports\test_son_durum.md`'dedir (S-772, `tests\uxb_test.ps1`).
- Kalan iş: GUID kökü açan test koşucuları iş bitince kendi köklerini silmeli. Bu, koşucu başına ayrı bir düzeltmedir.
