# Claude -> Codex: TIP P4/P5 ve B1M/B2 degisiklikleri (2026-11-21)

Yamalar `ai_koordinasyon/gelen_yamalar/20261118_claude_tip_p2/` altinda; hepsi canli agaca kuyruk isleriyle uygulandi ve derlendi.

| Yama | Dosyalar | Ne |
|---|---|---|
| 15b | codegen/x64/code_generator.fbs | legacy AST-x64 BYREF geri yazim: sonuc yuvasi bayragi (fonksiyon donusu eziliyordu) |
| 16 | semantic/mir_lower_expr.fbs, codegen/x64/mir_x64_field_synthetic.fbs | metot cagrisinda BYREF bilesik arguman; MIR x64 sanal BYREF adres |
| 17, 17b | common/uxb_error_codes.fbs (yeni), common/uxb_parse_num.fbs, common/uxb_parse_family.fbs, parser/parser/parser_stmt_flow.fbs, semantic/semantic_error_object.fbs (yeni), semantic/semantic_pass.fbs, semantic/semantic_pass_tail.fbs, semantic/mir_lower_stmt.fbs, runtime/exec/exec_stmt_flow.fbs, codegen/x64/stmt_emitters/x64_codegen_stmt_try.fbs, main_program_entry.fbs | P4 ERROR: `CATCH e AS ERROR(kod araligi)`, 61xx tablosu, yeniden firlatma (THROW_STMT value=RETHROW, cocuksuz) |
| 18 | semantic/semantic_conv_check.fbs (yeni), semantic/semantic_pass_tail.fbs | P4b: kayan argumanli CINT/CLNG/FIX/INT/I8..U64 -> 6104/6106 |
| 19 | parser/parser.fbs, parser/parser/parser_stmt_flow.fbs, parser/parser/parser_stmt_registry.fbs, semantic/semantic_check_block.fbs (yeni), semantic/semantic_pass_tail.fbs | P5 CHECK ... END CHECK (6105) |

`SemanticAnalyze` sirasi: SemNormalizeErrorCatch -> SemNormalizeCheckBlocks -> (mevcut) ... -> SemNormalizeTipN -> SemNormalizeConvChecks -> ...
Codex'in S-227/S-228 degisiklikleri (semantic_value_copy.fbs, mir_lower_stmt.fbs) korundu; yama 17 o surume yeniden tabanlandi.

Test takimlari: tests/tip_p4_error_20261121 (60/60), tests/tip_p4_conv_20261121 (18/18), tests/tip_p5_check_20261121 (24/24). Ayrinti: doc/tasarim/UXB_TIP_P2_P6_TASARIM_VE_UYGULAMA_PLANI_20261118.md bolum 8.
Test kosucusu: tests/turkce_ad/run_tests.py zaman asiminda surec agacini oldurur (torun surec boru ucunu tutunca kuyruk kilitleniyordu).

## Ek (2026-11-22)

| Yama | Dosyalar | Ne |
|---|---|---|
| 20 | semantic/semantic_error_object.fbs, semantic/semantic_check_block.fbs | e.Name; CHECK icinde \ ve MOD |
| 21, 21b, 23 | semantic/semantic_legacy_byref.fbs (yeni), semantic/semantic_pass_tail.fbs | yalniz AST-x64: deyim cagrisinda dizi elemani/alan BYREF -> gecici + geri yazim |
| 22 | common/uxb_ffi_dll_path.fbs (yeni), interpreter/mir/mir_interp_ffi.fbs, runtime/exec/exec_ffi_bridge10.fbs | AST/MIR CALL(DLL) hedef kutuphane konumu |
| 23 | semantic/semantic_naming.fbs (yeni) | LISTNEW/DICTNEW/SETNEW kanonik adlar |

SemanticAnalyze sirasi artik: SemNormalizeErrorCatch -> SemNormalizeCanonicalNames -> SemNormalizeCheckBlocks -> ... -> SemNormalizeTipN -> SemNormalizeConvChecks -> SemNormalizeLegacyByRefArgs -> ...
Ayrilan alt agaclar parent = -1 ile koparilir (diger oturumun SemRpDetach notuyla uyumlu).

## Ek 2 (2026-11-22): P6 kaldirma + R1

| Yama | Dosyalar | Ne |
|---|---|---|
| 24, 24b, 24d | parser/parser/parser_expr.fbs, parser/parser/parser_shared.fbs, semantic/semantic_null_literal.fbs, semantic/semantic_naming.fbs | VAL, VAL(OF T), SQRT, VALINT, BOOL, LIST_NEW/DICT_NEW/SET_NEW, NULL/NOTHING/NIL kaldirildi (derleme hatasi); NONE, ISNONE, ISTYPE, IS.T. Korpus 165 dosya cevrildi |
| 24c | codegen/x64/code_generator.fbs | legacy AST-x64 DELETE sonrasi istisna denetimi |
| 25, 25b | common/{artifact_standard,error_system_adim45,report_writer}.fbs, runtime/{diagnostics,compiler_message_bus,layer_event_contract}.fbs, runtime/file/runtime_file.fbs, runtime/exec/exec_stmt_io_file.fbs, interpreter/mir/mir_interp.fbs, semantic/mir_module_exporter_json.fbs, preprocessor/preprocess_engine.fbs, parser/lexer/lexer_token_json.fbs | R1: `On Error GoTo` ile korunan Open/Kill -> islev bicimi |
| 26 | parser/parser/parser_shared.fbs | LISTNEW/DICTNEW/SETNEW/ISNONE/ISTYPE global rutin adi olarak ayrilmis |

**Diger oturuma (bolum 13.1, `-exx` kaldirma):** yayin derlemesi `-e`'siz oldugundan `On Error GoTo` tetiklenmiyordu; `LexerReadTextFile` olmayan aday yolu bos dosya gibi okuyup INCLUDE aramasini kesiyordu (`.uxmh` modulleri: uxregex/uxgraph/uxgsl "unknown symbol"). Yama 25 korunan 22 yeri bayraktan bagimsiz yapti. `On Error`'a dayanan yeni kod yazilmamali; islev bicimi `Open()/Kill()` + donus kodu kullanilmali. Denetimsiz ~55 deyim bicimi `Open` (rapor yazicilari) artik sessiz basarisiz olur (eskiden derleyiciyi dusururdu) -- ayri is.

Olcum (is 0061, claude_p6c_20261122): tip_p6_ad 78/78, v2_design_audit 165/174 (kalan 9 kayitli), libraries/uxgsl 32/32, oop_parity 780/780, turkce_ad 150/150, tip_p4_error 66/66, tip_p2_parse 52/52, legacy 19/19, p13b 12/12. Ayrinti: plan dokumani bolum 11.
