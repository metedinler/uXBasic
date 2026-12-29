import re, sys, io
yol = sys.argv[1]
t = io.open(yol, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in t else '\n'
ON = '**G1 2026-12-29 (Claude, aday a19b):** '
notlar = {
 '213': ON + '**Durum:** `YAPILDI` — dört motor `UXB_MIXED_STRING_NUMERIC` derleme hatası verir (önceki bir düzeltmeyle kapanmış, kanıtsızdı). Test `tests/kv_kapanis/s213_sayi_arti_metin_hata` (4/4).',
 '459': ON + '**Durum:** `YAPILDI` — ondalık + metin dört motorda derleme hatası. Test `tests/kv_kapanis/s459_ondalik_arti_metin_hata` (4/4).',
 '460': ON + '**Durum:** `YAPILDI` — karışık sayı/metin artık anlam denetiminde reddedilir; x64 erişim ihlaline ulaşmaz. Test `tests/kv_kapanis/s459_ondalik_arti_metin_hata` (4/4).',
 '425': ON + '**Durum:** `YAPILDI` — `+x` ve `!b` değişkenle dört motorda doğru (`3`, `0`). Test `tests/kv_kapanis/s425_tekli_arti_degil` (4/4).',
 '426': ON + '**Durum:** `YAPILDI` (tasarım: BOOLEAN sayı değildir) — `(1 < 2) * 3` dört motorda `numeric operands required`; `I32(1 < 2) * 3` = `-3`. Testler `s426_karsilastirma_aritmetik_hata`, `s425_tekli_arti_degil` (4/4).',
 '166': ON + '**Durum:** `YAPILDI` — RETURN değeri bildirilen tipe uymazsa dört motorda derleme hatası. Test `tests/kv_kapanis/s166_return_tip_hata` (4/4).',
 '415': ON + '**Durum:** `YAPILDI` — `F128 = 1.5` dört motorda `1.5`, `f * 2` = `3`. Test `tests/kv_kapanis/s415_f128_ondalik` (4/4).',
 '214': ON + '**Durum:** `YAPILDI` — tip adı S-808 ile `BIGI` oldu (`BIGINT` açık retle karşılanır); 25! dört motorda doğru. Test `tests/kv_kapanis/s214_bigi_faktoriyel` (4/4).',
 '225': ON + '**Durum:** `YAPILDI` — kök neden: kullanıcı yordamı argümanları hiç tip denetiminden geçmiyordu (yalnız INTERFACE parametresi denetleniyordu); x64 çöp, JS NaN/BigInt hatası, WASM çöp. **Düzeltme:** `src/semantic/semantic_step3_gate.fbs` `Step3ValidateInterfaceArguments` skaler parametrelerde (I8…U64, F32…F128, STRING, BOOLEAN; dizi `T[]` hariç) DIM/RETURN ile aynı örtük atama kuralını uygular → `UXB_ARG_TYPE: argument N of P (X AS I32): ...`. S-802 (aynı adlı SUB/değişken) için `SYM_*` çıkarımı atlanır. Testler `g1_arg_tip_metin_hata`, `g1_arg_tip_ondalik_hata`, `g1_arg_tip_sayi_metne_hata`, `g1_arg_tip_izinli` (4/4); `tests/wasm_types/s005_long_width` aralık dışı sabit yerine açık `I32(...)` daraltmasına çevrildi.',
 '226': ON + '**Durum:** `YAPILDI` — `P(2.5)` (I32 parametre) dört motorda `UXB_ARG_TYPE ... requires explicit cast`; açık `I32(2.5)` / `FIX(3.9)` çalışır. Kök neden ve düzeltme S-225. Testler `g1_arg_tip_ondalik_hata`, `g1_arg_tip_izinli` (4/4).',
 '416': ON + '**Durum:** `YAPILDI` (MIR, x64, JS) — kök neden iki katmanlı: `src/interpreter/common/interp_extnum_runtime.fbs` `UXBInterpExtNumApplyDeclared` yalnız BIGI\'yi genişletiyordu (BIGF/BIGD/BALL\'a yazılan sayı yanlış etiketle kalıp boş basılıyordu); `interp_value.fbs` varsayılan değer BIGF/BIGD/BALL için boş METİN\'di. İkisi de düzeltildi. Test `tests/kv_kapanis/s416_bigf_bigd_baslatma` (MIR x64 JS). WASM\'da `BIGF = 2.5` → `2` (kırpma) — S-422\'ye işlendi, G3.',
 '218': ON + '**Durum:** `YAPILDI` — tip konumunda (AS ardından) LONG, INTEGER, DOUBLE, SINGLE, SHORT, BYTE, UBYTE, USHORT, ULONG, UINTEGER, LONGINT, ULONGINT → `UXB_OLD_TYPE_NAME: LONG eski tip adi; I32 kullanin (S-218)` (`src/parser/parser/parser_stmt_dispatch.fbs`, S-808 ile aynı belirteç taraması). Değişken adı olarak serbest. Testler `s218_eski_tip_long_hata`, `s218_eski_tip_double_param_hata`, `s218_eski_ad_degisken_adi_serbest` (4/4). Etkilenen 7 test dosyası kanonik adlara çevrildi; `game/prismquest/prism_quest.uxb` (1 satır `AS INTEGER`) game/ kuralı gereği Mete\'ye bırakıldı; xtestx/ arşivleri dokunulmadı.',
 '422': '**G1 notu 2026-12-29 (Claude):** WASM `DIM d AS BIGF = 2.5 : PRINT d` → `2` (sessiz kırpma, MIR/x64/JS `2.5`); `tests/kv_kapanis/s416_bigf_bigd_baslatma` WASM\'ı bu yüzden dışarıda bırakır. G3\'te ilk iş.',
}
say = 0
for n, s in notlar.items():
    m = re.search(r'^## S-' + n + r'\b[^\n]*\n', t, re.M)
    if not m:
        print('yok', n); continue
    if s[:30] in t[m.end():m.end()+1500]:
        continue
    t = t[:m.end()] + s + nl + nl + t[m.end():]
    say += 1
yeni = ('## S-851 — Varsayılan değerli parametre (`d AS I32 = 4`) `uxb ast` fiilinde AST sözleşme hatası veriyor' + nl +
 '**Bulundu:** 2026-12-29 (Claude, G1 argüman tipi çalışması) · **Durum:** `YAPILDI` (aday a18x)' + nl +
 '`SUB T(c AS I32, d AS I32 = 4)` → `uxb ast`: `AST sozlesme denetimi basarisiz: ROLE_LIST node must not use left/right: #7:PARAM_DEFAULT` (çıkış 17). `run` doğru çalışıyordu (`5`, `3`); yalnız AST dökümü/sözleşme kapısı düşüyordu.' + nl +
 '**Kök neden:** `PARAM_DEFAULT` ifadesini belgeli biçimde `.left`\'te tutar (`semantic_param_defaults.fbs`), ama `src/parser/ast_contract_gate_adim04.fbs` bu düğümü eski left/right izinli listesinde bilmiyordu.' + nl +
 '**Düzeltme:** `PARAM_DEFAULT` izinli listeye eklendi (uyarı, hata değil). Test: `tests/kv_kapanis/g1_arg_tip_izinli` varsayılan parametreyi dört motorda koşar; `uxb ast` elle doğrulandı (20 düğüm).' + nl + nl)
if '## S-851 ' not in t:
    i = t.find('## S-850 ')
    j = t.find(nl + '## ', i + 5)
    t = t[:j + len(nl)] + yeni + t[j + len(nl):]
io.open(yol, 'w', encoding='utf-8', newline='').write(t)
print('islendi', say)
