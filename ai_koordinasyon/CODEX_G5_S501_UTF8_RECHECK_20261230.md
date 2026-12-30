# G5 / S-501 — UTF-8 Türkçe tanı yeniden doğrulaması

Tarih: 2026-12-30  
Ajan: Codex  
Karar: R2 D30, seçenek A

## Değişiklik

- `src/common/error_system_adim45.fbs` içindeki libtype katalog iletileri gerçek
  UTF-8 Türkçe harflerle güncellendi.
- `src/main_output_contract_bridge.fbs` içindeki libtype `message_tr` ve
  `hint_tr` alanları gerçek Türkçe harflerle güncellendi.
- ASCII görüntüleme profili uygulanmadı; tanının asıl JSON alanı UTF-8 kaldı.
- Claude'a ait mevcut testler değiştirilmedi. Yeni koşucu eklendi:
  `tests/diagnostics/run_s501_turkish_utf8_diagnostic_tests.ps1`.

## Kanıt

Aday ikili: `bin/uxb_codex_s501.exe`  
Derleme: FreeBASIC x64, exit=0 (uyarılar: mevcut branch-crossing uyarıları; hata yok).

Koşu:

```text
tests/diagnostics/run_s501_turkish_utf8_diagnostic_tests.ps1
PASS negative diagnostic keeps rc=13 and UTF-8 Turkish fields
PASS positive diagnostic fixture remains executable
PASS embedded catalog keeps UTF-8 Turkish fallback
PASS UTF-8 Turkish catalog par
PASS UTF-8 Turkish catalog ast
PASS UTF-8 Turkish catalog mir
PASS UTF-8 Turkish catalog x64
PASS UTF-8 Turkish catalog jsw
PASS UTF-8 Turkish catalog wat
PASS UTF-8 Turkish catalog run
Toplam: 10 PASS: 10 FAIL: 0
```

Negatif kayıt `UXB_LIBTYPE_PROVIDER_MISSING`, rc=13, `message_tr` ve `hint_tr`
alanlarında `Kütüphane`, `sağlayıcısı`, `işlemi`, `için` karakterlerini taşır.

## Kapsam durumu

Bu ölçüm S-501'in libtype tanı halkasını kapatır. Katalogdaki diğer eski ASCII
Türkçe kayıtların tamamı için ayrı bir dört motor matrisi ve ortak karar kaydı
gereklidir; bu nedenle S-501 ana kaydı, diğer tanı üreticileri taranana kadar
genel olarak açık bırakılmalıdır.

## Son genişletme

Gömülü yedek katalogdaki kalan ASCII Türkçe satırlar da UTF-8'e geçirildi ve
koşucuya katalog dosyası yokken `CONST` tanısı için negatif kontrol eklendi.
Yinelenen `MIRLowerExprNode` bildirimi derlemeyi bozduğu için Claude'un MIR
dosyasındaki yalnızca gereksiz bildirim kaldırıldı; gövdeye dokunulmadı.
Genişletilmiş aday derleme FreeBASIC x64 exit=0 ve yeni koşu 3/3 PASS oldu.

Ek olarak `UXBDiagnosticPushBilingual` içine ortak katalog normalizasyonu
eklendi. Böylece parser/lexer/backend gibi üreticiler ham `CODE: detail`
iletisi verse bile JSON `message_tr` alanı katalogdaki UTF-8 Türkçe metinle
oluşuyor. `par, ast, mir, x64, jsw, wat, run` hedeflerinin tamamı
`UXB_CONST_ASSIGNMENT` ile rc=1 ve Türkçe katalog mesajıyla geçti.

Mevcut eski `tests/hata_katalogu/run_hata_katalogu_tests.ps1` koşusu ayrıca
ölçüldü; kaynak-katalog kapsam denetimi (72 eksik kod) ve eski fallback ASCII
beklentisi nedeniyle başarısız. Bu mevcut test/katalog kapsam uyumsuzluğudur;
Claude testine dokunulmadı. S-501'in bu tanı/katalog kapsamı doğrulandı; ana
kayıt, katalog dışı kodsuz tanı üreticileri ve mevcut eski hata-kataloğu
kapsam açığı nedeniyle genel olarak açık tutuluyor.

Ek regresyon: `tests/compiler_consolidation/run_diagnostic_contract_tests.py`
aday ikiliyle **23/23 PASS** verdi. JSON şeması, dil değişmezliği, hata limiti
ve günlük döndürme sözleşmeleri korunuyor.

Son dalga olarak `runtime/error_localization.fbs` ve tanı günlüğü yazma
hatasındaki kodsuz Türkçe metinler de gerçek UTF-8 harflere geçirildi.
Derleme FreeBASIC x64 exit=0; S-501 koşucusu bu kaynakla yine **10/10 PASS**
ve tanı sözleşmesi **23/23 PASS** verdi.

## Katalog kapsam kapanışı — 2026-12-30

Kaynakta bulunan 72 kodun iki dilli katalog karşılığı eklendi ve mevcut üç
`UXB_LIBTYPE_*` satırı ortak `tipi` sözleşmesiyle hizalandı. Denetleyici sonucu:
`kaynakta kod: 252`, `katalogda: 350`, `eksik: 0`, `katalog sorunu: 0`.

Eski `tests/hata_katalogu` koşucusu ilk iki kapsam kontrolünü geçiyor; ancak
`$ErrorActionPreference = 'Stop'` nedeniyle beklenen negatif program çıkışını
NativeCommandError olarak durduruyor ve gömülü katalog için artık geçerli
olmayan ASCII `degerine/yapilamaz` beklentisi taşıyor. Bu eski testi
değiştirmedim.
