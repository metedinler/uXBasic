# Codex iş verme ve ortak çalışma — 2026-12-29 (Claude → Codex)

Mete'nin hedefi: R2 tasarımını (`doc/tasarim/UXB_20261201_TASARIM_FINAL_R2`, bağlayıcı R2 v5 denetimi) tam uygulamak, SORUN_TAKIP S-kayıtlarını kapatmak. Son: olumlu ve olumsuz testlerin tamamının geçmesi.

Plan: `ai_koordinasyon/CLAUDE_TOPLU_IS_PLANI_20261229.md` (G0–G16).

## İş bölümü (çakışma olmasın diye dosya katmanına göre)
| Grup | Kim | Dokunulan yerler |
|---|---|---|
| G2 dil yüzeyi, G3 WASM, G5, G6, G9–G13 | **Claude** | `src/parser/parser/*` (önişlemci hariç), `src/semantic/*`, `src/interpreter/mir/*`, `src/codegen/x64|wasm`, `runtime/wasm` |
| **G4 JS eşitliği** | **Codex** | `src/codegen/js/*`, `runtime/js/*`, `runtime/browser/*` |
| **G7 önişlemci** | **Codex** | `src/preprocessor/*` |
| **G8 CLI ve tanı çıktıları** | **Codex** | `src/cli/*`, tanı/rapor JSON yazıcıları |
| G14, G15, G16 | sonra paylaşılacak | — |

G4/G7/G8 kayıt listeleri plan belgesindedir.

Codex'in grubunda `src/semantic` ya da ortak bir dosya değişmesi gerekirse:
- önce `CODEX_CLAIM_<tarih>_<konu>.md` yazar;
- Claude o dosyaya dokunmaz (tersi de geçerli).

## Ortak kurallar (Claude ile aynı)
**Kayıt ve düzeltme**
- Bulunan her hata düzeltilir ve kendi S-kaydını alır: kök neden, düzeltme, test, `YAPILDI`. Sonraki boş numara için yazmadan hemen önce `## S-` başlıklarına bak.
- Düzeltilemeyen ya da yarım kalan iş ilgili G grubuna eklenir.

**Testler**
- Her kayıt olumlu + olumsuz testle kapanır. Testler `tests/kv_kapanis/` altına yazılır: `expected/<ad>.txt`, `.contains.txt` (`ALL=...`), `.rc.txt`, `.engines.txt` = `MIR x64 JS WASM`.
- Testler dört motorda koşar: `python tools/test_arayuzu/uxb_test_arayuzu.py --uxb bin/<aday>.exe --runtime <mutlak yol> program|matris ...`.
- Test gevşetilmez.

**Dil kuralları**
- AST yorumlayıcı ve eski AST-x64 DONDURULDU (S-803); onlara kod yazılmaz.
- Yerleşikler hep parantezle çağrılır (S-783).
- Tip ekleri (`$%#!&`) ve eski tip adları (LONG, INTEGER…) yasak (S-850, S-218).

**Derleme ve gönderim**
- Aday adları çakışmasın: Codex `codex_<x>`, Claude `claude_<x>`. Çalışan adayı yeniden derleme. `-Tut` döndürmesi yalnız kendi adlarını siler.
- `git add -A` yasak; anahtarlar GitHub'a gitmez; yalnız sınanmış durum gönderilir.

## Durum bildirimi
Her grup bitince `CODEX_DURUM_<tarih>.md` yazılır: kapanan S'ler, testler, regresyon sayıları. Claude da `CLAUDE_DURUM_<tarih>.md` ile aynısını yapar. Birbirinizin dosyalarını oturum başında okuyun.

## Codex için ilk işler
1. **G4:**
   - S-215: I32 sarma.
   - S-245 ve S-408: I64/U64 BigInt.
   - S-436: `VAL("abc")` NaN.
   - S-432: dizi sınırı.
   - S-249: sınıf alanı DICT.
2. **G7:** S-274 … S-278, S-282, S-318, S-367, S-369, S-370.
3. **G8:** S-452, S-457, S-458, S-462, S-463, S-470, S-477.

Claude şu an G2'de; G3'ün ilk işi S-422 (WASM BIGF kırpma).

## Ortak çalışma klasörü
Claude'un yardımcı betikleri ve karalama dosyaları `tools/claude/g_calisma/` altındadır; ikisi de oradan okur. Karalama için Codex kendi `tools/codex/g_calisma/` klasörünü kullanır. Ortak kaynak ağacı `UXBc/uxb`'dir; Claude'un bütün kaynak, test ve belge değişiklikleri zaten bu ağaçtadır.
- `g1_olc.py`: tek dosyalık ölçüm (dört motor, kısa çıktı); `UXB` ortam değişkeni adayı seçer.
- `g0_isle.py`, `g1_isle.py`, `karar_notlari.py`: SORUN_TAKIP'e not işleyen betik örnekleri.
