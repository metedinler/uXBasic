# x86 emeklilik envanteri ve planı — 2026-10-24 (Claude)

**Karar (Mete, 2026-10-24):** "x86'ya ait olan ne varsa emekli olacak; AST yorumlayıcı ve AST-x64 derleyici motoru
kalacak." (Eski AST-x64'ü emekli etme önerisi reddedildi; 2026-10-14 "dondurulmaz" kararı geçerli.) Kayıt: S-666.

Bu belge kod DEĞİŞTİRMEZ; yalnız envanterdir. Taşıma/silme yok: emekli edilen dosya `_retired/x86/` altına taşınır
(silinmez; Mete'nin "belge silinmez" kuralı). Aşağıdaki her satırın dayanağı 2026-10-24 canlı ağaçtaki aramalardır.

## A. Çağıranı olmayan ölü kod (güvenle taşınır)

| Öğe | Kanıt |
|---|---|
| `src/codegen/x86/ffi_call_backend.fbs` (`FfiX86Backend*`, NASM x86 saplama/CSV üretici) | `FfiX86BackendValidate/EmitPlan/EmitNasmStubs/EmitArtifacts` için `src` içinde **sıfır çağrı**; yalnız tanım satırı var |
| `src/wrappers/uxb_codegen_bundle_wrapper.fbs:5` `#include once "../codegen/x86/ffi_call_backend.fbs"` | tek tüketici; include satırı kaldırılır |
| `compiler/scripts/run_emit_x86_codegen_artifacts.bat` | x86 yapıt betiği; CLI tarafı zaten `CLI_TARGET_RETIRED` döndürüyor |
| `tests/run_ffi_x86_resolver_exec_ast.bas` + `tests/manifest.csv` satırı | AST'de x86 çözümleyici yolunu sınayan eski deneme |
| `src/main_program_entry_part2.fbs:355-357` yorumu "src/retired/x86 altında" | yanlış: böyle klasör yok; kök `_retired/` boş. Yorum düzeltilir |

## B. Çalışma zamanı x86 FFI zinciri (yalnız 32 bit ABI'de erişilir)

`src/runtime/exec/exec_eval_builtin_categories.fbs:94` `If ExecGetActiveFfiAbiName() = "WIN64-MSABI" Then … Return`
dalı **her 64 bit derlemede** döner; 140-175. satırlardaki x86 dalı (`ExecResolveX86InteropTarget`,
`ExecTryInvokeDirectX86I32`, `ExecTryInvokeResolvedX86I32`) yalnız 32 bit derleyicide çalışırdı. 32 bit derleyici üretimi
emekli olunca bu zincirin tamamı ulaşılamaz kod olur:

- `exec_eval_builtin_categories.fbs` 140-175 (x86 dalı) ve `resolverMode` yalnız o dalda kullanılıyorsa onunla ilgili okuma;
- `exec_ffi_runtime.fbs`: `ExecFfiX86ResolverAppend`, `ExecFind*X86*`, `ExecUpsertX86SymptrMap`, `ExecAppendX86ResolvedProc`,
  CSV yükleyici (`ExecLoadFfiX86ResolverIfNeeded`), `ExecResolveX86InteropTarget`, `ExecTryInvokeResolvedX86I32`,
  `ExecTryInvokeDirectX86I32`, `ExecX86FfiValidateCleanupContract`, `ExecDebugGetFfiX86*` (12 işlev), varsayılan yol
  `interop/ffi_call_x86_resolver.csv` (bu dosya hiçbir yerde yok);
- `exec_types.fbs` 152-231: `ExecFfiX86ResolverEntry/ResolvedEntry/SymptrMapEntry` türleri ve 20 kadar `ffiX86*` alanı;
- `exec_state_value_utils.fbs` 56-86: bu alanların sıfırlanması.

**Dikkat (kullanım doğrulanacak):** `ExecSetFfiResolverPath/Mode` ve `ExecGetFfiResolverMode` x64 dalında da
kullanılıyor olabilir (ENFORCE/REPORT_ONLY politikası). Silmeden önce çağıranlar tek tek okunacak; x64'e hizmet eden
parça "x86" adından arındırılarak KALIR, yalnız x86'ya özgü parça gider.

## C. Hedef adı kabul listeleri ("X86/WIN32/I386" kabul eden yerler)

`src/target/target_support.fbs:10`, `src/runtime/ffi_registry.fbs:30`, `src/runtime/ffi/runtime_ffi.fbs:610`,
`src/runtime/services/runtime_service_matrix.fbs:60`, `src/codegen/x64/inline_backend.fbs:202-277` (satır içi
makine kodunda `X86/X86_32/I386/WIN32` hedefi), `src/backend/target/target_registry.fbs`,
`src/backend/backend_cli_args.fbs`, `src/backend/backend_native_report_writer.fbs`, `src/backend/backend_pipeline_gate.fbs`,
`src/main_program_entry.fbs` (`x86EmitMode`, `--emit-x86`, `--target-x86`), hata kataloğu `E.0520 X86`
(`src/common/error_system_adim45.fbs`, `src/runtime/error_localization.fbs`).

Karar ilkesi: x86 adı verilince **net, tek tip hata** ("x86 hedefi emekli edildi…") verilir — bu zaten
`src/backend/common/backend_target.fbs` (`UXB_TARGET_X86_RETIRED`) ve CLI'da (`cli_verb_dispatch.fbs:106`,
`cli_registry_adim41.fbs` 429/946) yapılıyor; BU KALIR (kullanıcıyı yönlendiren emekli iletisi). Kabul listelerinden
"X86" çıkarılır ki sessizce "kabul edilen hedef" gibi görünmesin. Satır içi makine kodu `TARGET X86` için aynı emekli
iletisi verilir (dil yüzeyi değişikliği → kılavuz sayfası güncellenir).

## D. Derleme ve araç betikleri (32 bit derleyici / kütüphane üretimi)

`compiler/scripts/build_uxb_main_64.ps1` (14: `-SkipX86`, `UXB_BUILD_X86`), `build_64.ps1` (S-451),
`build_cbase_libraries.ps1` (11; `compiler/compiler/scripts/` altında aynı betiğin kopyası var), `build_c_full_api.ps1`,
`resolve_uxb_toolchain.ps1`, `run_adim13_backend_gate.ps1` (5), `tools/run_ffi_conv3_native_lanes.ps1` (6),
`tool_py/tools/control/uxb_switchboard.ps1` (6), `UXB_TARGET_ARCH=x86` (S-449). Her biri okunup "32 bit yolu" ayıklanacak;
64 bit yol değişmeyecek. Bu betikler Codex'in yeni S-656/S-660 araç düzenlemesine yakın: Codex'in DURUM notu okunup
çakışma önlenecek.

## E. Belge ve kılavuz

Kılavuz şablonları ve `docs/` içinde x86 anlatımı (arama: `uxb_context_index.py search "x86"`); emekli iletisi
kılavuzda "◇ EMEKLİ" olarak tek yerde anlatılır.

## Uygulama sırası (her aşamada: ak bindirmesi → derleme → tam regresyon → iniş)

1. **Aşama 1 (A):** ölü dosyaları `_retired/x86/` altına taşı, include satırını sil, yorumu düzelt. Risk: çok düşük.
2. **Aşama 2 (B):** çalışma zamanı x86 zinciri; çağıran doğrulaması ŞART; FFI paketleri (`abi_model`, `memoryref_model`,
   `library_type_contract`, `dll_type_list`, ffi lane testleri) ve 6 motor karşılaştırması.
3. **Aşama 3 (C):** kabul listeleri + satır içi makine kodu `TARGET X86` iletisi; testler `inline*`, `diagnostics`, `cli_flags`.
4. **Aşama 4 (D, E):** betikler ve belgeler; S-449 ve S-451 bu aşamada "kapsam dışı: x86 emekli" notuyla kapanır.

Her aşama sonunda `SORUN_TAKIP.md` S-666 satırı ve bu belge güncellenir. Hiçbir dosya kalıcı silinmez.

## Aşama 2 uygulama sonucu (2026-10-26, `bin\uxb_k1022w.exe`; CANLIDA)

B grubundaki her madde uygulandı; kaldırılan kod BİREBİR `_retired/x86/` altındadır.

| Dosya | Satır | Ne gitti |
|---|---:|---|
| `src/runtime/exec/exec_ffi_runtime.fbs` | −638 | resolver yol/kip ayarları, x86 çözümleyici/CSV yükleyici, x86 sembol-işaretçi eşlemesi, `ExecX86FfiValidateCleanupContract`, `ExecDebugGetFfiX86*`, `ExecResolveX86InteropTarget`, `ExecTryInvokeResolvedX86I32`, `ExecTryInvokeDirectX86I32` |
| `src/runtime/exec/exec_types.fbs` | −40 | `ExecFfiX86ResolverEntry/ResolvedEntry/SymptrMapEntry` türleri, `ffiResolverPath/Enforce`, `ffiX86*` alanları |
| `src/runtime/exec/exec_eval_builtin_categories.fbs` | −35 | `resolverMode` okuması ve erişilemeyen x86 dalı; yerine açık ret: "x86 (32 bit) hedefi emekli edildi; yalniz WIN64-MSABI desteklenir" |
| `src/runtime/memory_exec.fbs` | −19 | `gFfiDefaultResolverPath/Enforce`, 15 adet `gFfiX86*` tanımı, `ffiResolver*` atamaları (envanterde adı geçmemişti; çağıran taramasında çıktı) |
| `src/runtime/exec/exec_state_value_utils.fbs` | −15 | `ffiX86*` sıfırlama satırları (0 satır eklendi) |

**Arşiv:** `_retired/x86/exec_ffi_x86_chain.fbs` (işlevler), `_retired/x86/exec_types_x86_alanlari.txt` (türler, alanlar, sıfırlama/#define satırları, eski kategori dalı). Test düzenekleri: `_retired/x86/tests/` (15 `run_ffi_x86_*` dosyası, `probes/` ve `enum_tests/` alt yapısı korunarak) + `satirlar_*.csv` (4 CSV'den çıkarılan 5'er satır).

**Çağıran doğrulaması (tarama: `ExecFindX86|gFfiX86|ExecGetFfiResolver|ExecSetFfiResolver|ffiResolver|ffiX86|ExecResolveX86|ExecTryInvokeResolvedX86|ExecLoadX86|gFfiDefaultResolver`):** canlı kaynakta yalnız yukarıdaki 5 dosya + emekli edilen test düzenekleri + arşiv dizinleri (`uXBasic_PATCH*`, `UXB_TYPED_TASK_*`; etkin değil). Envanterdeki "Dikkat" kaygısı sonuçlandı: `ExecSetFfiResolverPath/Mode` ve `ExecGetFfiResolverMode`'un x64 dalında çağıranı YOKTU; x64 FFI politikası (`ExecSetFfiPolicyPath/Mode`) ayrı bir mekanizmadır ve KALDI.

**Doğrulama:** `fbc -r` sözdizimi rc=0; k1022w derlemesi; 4 FFI programı AST/MIR/x64/eski AST-x64'te `k1022v` ile aynı; tam model regresyonu 4148/4184 (64/69 paket) — k1022v ile aynı beş düşüş ve aynı sayılar (dosya_tutamaci, turkce_ad, task_model, task_sync, exceptions_cross); kv_kapanis 303/303; preprocessor_effects 133/133; abi_model, memoryref_model, library_type_contract, dll_type_list, task_legacy_v2 temiz.

**Bilinçli kalan:** `ExecGetActiveFfiAbiName` içindeki `#Else → "X86-32"` dalı (yalnız 32 bit derlemede etkin; 32 bit derleme betikleriyle birlikte Aşama 4'te). Yeni açık ret iletisi 64 bit derlemede erişilemez olduğundan doğrudan sınanamaz; derleme zamanı koşulu (`__FB_64BIT__` ⇒ "WIN64-MSABI") ile dayanaklıdır.

## Aşama 3 uygulama sonucu (2026-10-26, `bin\uxb_k1022x.exe`; CANLIDA)

C grubu uygulandı. Envanterde olmayan ve keşifle çıkanlar ayrıca işaretlidir (*).

| Dosya | Ne oldu |
|---|---|
| `src/target/target_support.fbs` | `X86` "IMPLEMENTED" listesinden çıktı |
| `src/runtime/ffi_registry.fbs` | `X86` ve `WIN32` kabulü çıktı (`WIN64` kaldı) |
| `src/runtime/ffi/runtime_ffi.fbs` | `UXBRuntimeFfiDispatch` yalnız `NATIVE`/`X64` kabul eder |
| `src/runtime/services/runtime_service_matrix.fbs` | `X86` çıktı |
| `src/codegen/x64/inline_backend.fbs` | `INLINE("x86"/"x86_32"/"i386"/"win32",…)` → `inline-x64: x86 (32-bit) INLINE blocks are retired; use arch "x64" at line N`; 32 bit politika dalı (`ABI=WIN32`, `STACK=4`, `CLEANUP=`) silindi |
| `src/build/interop_manifest.fbs` (*) | `TARGET_ARCH` x86 ailesi (`x86`, `x86_32`, `i386`, `i686`, `win32`, `windows32`, `32`) → `interop: TARGET_ARCH=… is a retired 32-bit (x86) target; only x64 is supported`; `-m32` / `-f win32` seçimi silindi (S-449) |
| `src/cli/cli_verb_dispatch.fbs` (*) | ortak kapı `UXBCliX86Requested`: `--emit-x86`, `--target-x86`, `--target x86\|win32\|windows32\|i386\|i686` her fiilde `CLI_TARGET_RETIRED`, çıkış 20 (S-686). Eskiden yalnız `x86` fiili reddediliyordu |
| `src/common/error_system_adim45.fbs`, `src/runtime/error_localization.fbs` | `E.0520` (x86 kod üretim hatası) ve `FFI-X86:` çevirisi emekli (üreticisi yoktu); numara yeniden kullanılmaz |
| `src/main_program_entry.fbs`, `src/backend/backend_cli_args.fbs` | ölü `x86EmitMode` kaldırıldı |
| `compiler/scripts/run_adim13_backend_gate.ps1` (*) | `--emit-x86` beklentisi "reddedilir"e çevrildi (yoksa kapı düşerdi) |

**Bilerek KALAN (emekli iletisi veren ya da Aşama 4):** `backend_target.fbs` (`UXB_TARGET_X86_RETIRED`), `target_registry.fbs`, `cli_verb_dispatch.fbs` `Case "x86"`, `cli_route_matrix.fbs`, `cli_registry_adim41.fbs` (34/81, "Emekli"), `cli_backend_route_close_adim27.fbs`, `main_program_entry_part2.fbs` izleme satırı; Aşama 4: `backend_native_report_writer.fbs` + `x86RegistryOutPath` ("X86_RETIRED" rapor dosyası; `run_adim13_backend_gate.ps1` ile birlikte), `exec_ffi_runtime.fbs` `#Else "X86-32"`, 32 bit derleme betikleri.

**Test:** yeni `tests/x86_emeklilik` (28 kontrol: 12 CLI + 2 kontrol, 4 INLINE arch + x64 kontrolü, 7 ortam değeri + x64 kontrolü, 1 politika `ARCH=`); `run_all_model_tests.ps1` içinde kayıtlı. `k1022w` ile ilk 26 kontrolün 21'i düşer. Eski birim düzenekleri (`run_inline_x86_backend__dup1.bas`, `run_cmp_interop_arch_matrix__dup1.bas`, `enum_tests` kopyaları) ve 4 CSV'den 2'şer satır `_retired/x86/tests/` altına taşındı.

**Doğrulama:** tam model regresyonu k1022x: 4176/4212 kontrol, 65/70 paket — `k1022w` ile aynı beş düşüş ve sayılar (dosya_tutamaci 1, turkce_ad 1, task_model 26, task_sync 7, exceptions_cross 1); fark yalnız yeni 28 kontrol. kv_kapanis 303/303, preprocessor_effects 133/133.

## Aşama 4 uygulama sonucu (2026-10-26, `bin\uxb_k1022y.exe`; CANLIDA — Codex'in S-685 betikleri hariç)

**Envanter düzeltmesi:** D grubu fazla geniş çıkmıştı. `build_cbase_libraries.ps1` ve `build_c_full_api.ps1`'deki "x86" eşleşmelerinin hepsi `x86_64` / `pei-x86-64` (64 bit denetimi); 32 bit yolu YOKTUR. `resolve_uxb_toolchain.ps1` yalnız `x86_64-w64-mingw32-gcc` arar. Gerçek 32 bit derleme yolu tek yerde: `compiler\scripts\build_uxb_main_64.ps1`.

| Öğe | Sonuç |
|---|---|
| `tools/run_ffi_conv3_native_lanes.ps1` | tümü x86 şeridi (girdileri Aşama 1-3'te emekli, çağıranı yok) → `_retired/x86/tools/` |
| kök `build_32.bat` | → `_retired/x86/build_32.bat` |
| `src/codegen/x86` (boş klasör) | → `_retired/x86/bos_klasor_src_codegen_x86` (guard_delete silmeyi engeller) |
| `tool_py/tools/control/uxb_switchboard.ps1`, `workspace_root_helpers.ps1` | `build-compiler-x86`, `-NativeArch x86`, `Resolve-UxbCompilerExe -Arch x86` → açık emekli hatası (`ValidateSet` değerleri kalır ki ileti PowerShell'in "kümeye ait değil" hatasından önce görünsün) |
| `compiler/scripts/run_adim15_ffi_library_import_gate.ps1` | var olmayan `src/codegen/x86/mir_x86_ffi_contract_gate_adim15.fbs` "MISSING" satırı çıktı |
| `src/wrappers/uxb_main_wrapper.bas` (*) | başına `#Error` ("32 bit (x86) derleme emekli edildi (S-666); 64 bit fbc (fbc64) ile derleyin"): `fbc32` çıktısında İLK hata. Ölçüm: gerçek kaynak `fbc32` ile zaten derlenmiyor (`string_pin.fbs`, `runtime_memory.fbs` 64 bit işaretçi hataları) |
| `src/runtime/exec/exec_ffi_runtime.fbs` | `ExecGetActiveFfiAbiName` tek değer (`"WIN64-MSABI"`); 32 bit `#Else` dalı kalktı |
| `mir_interp_ffi.fbs`, `runtime_ffi.fbs`, `mir_evaluator.fbs`, `exec_ffi_runtime.fbs` (*) | 7 işaretçi-genişliği `#Ifdef __FB_64BIT__ … #Else` (32 bit) dalı → 64 bit satır |
| `backend_native_report_writer.fbs`, `backend_cli_args.fbs` | x86 kayıt CSV'si (`adim8_x86_emit_registry.csv`) ve matris CSV'sindeki `x86_decision` sütunu kalktı. Bu hat hiçbir yerden çağrılmıyor (S-688) |
| `main_program_entry_part2.fbs` | "FFI_EMIT x86 retired" izleme satırı kalktı |

**Test:** `tests/x86_emeklilik` 34 kontrol (+6: switchboard x2, yardımcı x86 ve x64 kontrolü, arşiv taşıması, `fbc32` koruması). `fbc32` sınaması `UXB_TEST_SOURCE_ROOT` ile aday kaynağı inmeden sınar; canlı korumasız kaynakta düşer (ayırt edici).

**Doğrulama:** tam model regresyonu k1022y: 4182/4218, 65/70 paket — `k1022x` ile aynı beş düşüş ve sayılar, fark yalnız +6 kontrol.

**KALAN (Codex'in S-685 alanı; bugün 07:12 ve 12:16'da değişmiş, DOKUNULMADI):** `compiler\scripts\build_uxb_main_64.ps1` (satır 6 `-SkipX86`, 14-15 `UXB_BUILD_X86`, 27 PE makine etiketi (kalabilir), 67 `fbc32` denetimi, 74 yorum, 83, 157-165 `uxb_x86.exe` üretimi ve özet JSON `x86` alanı) ve kökteki `build_64.ps1` (`-SkipX86` geçişi). Bunlarla birlikte: `run_adim10_semantic_step5_gate.ps1:36` ve `Collect_UXB_Debug.ps1:103` (`-SkipX86` geçişi), `06_Clean_Release_Runner_Products.ps1` "koru" listesindeki `bin/uxb_x86.exe`. Kalabilecekler: PE makine etiketi okuyucuları (`library_doctor.ps1`, `build_runtime_dll.ps1`: 32 bit DLL'i tanımak için teşhis), `x86_64` gcc/objdump adları, "Program Files (x86)" yolu. S-451 ve S-666 bu kalanlar bitince kapanır.
