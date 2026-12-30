# Uygulayıcı AI için çalışma emirleri (sorumluluk ve sıra)

**Asıl kaynak:** `uxb(28.10).zip`. Yeni görevde kendisinden başka bir ZIP'teki önceki birleşik kaynakları temel alma. Tarihli kaynak sürümü ve git diff kimliğini rapora yaz.

## Ana hat: S-030 (öncelik 1)
- [ ] S030-A STRING read/snapshot/owned temporaries: `mir_sync_pass.fbs` → `mir_x64_task_v2.fbs` → `uxb_runtime_mir.cpp` ve legacy sync. Sahiplik sonucu yoksa en küçük kod düzeltmesi.
- [ ] S030-B CLASS owner/generation/pin/DELETE: mevcut codec, destructor once ve alias safety.
- [ ] S030-C exception/cancel/RETURN/FINALLY cleanup: tek cleanup yolu.
- [ ] S030-D FFI borrowing ve JS/WASM worker capability: gerçek worker ile senkron fallback ayrımı.

## Sayısal sıradaki izleyen iş
- [ ] S-031 ITER sözleşmesi, S-030 owned lifetime kesinleştikten sonra kodla.
- [ ] S-034 özel MIR doğrulayıcı kapısı farklarını tekleştir (boş blok uyarı mı hata mı karara bağla).
- [ ] S-036/S-038 kalan array/collection/generator yollarını matrise göre tamamla.
- [ ] S-039–S-043 durum/sürüm/kanıt indeksini otomatik üret, eski kayıt silme.
- [ ] S-049/S-052/S-056 alt kapsamlarını tek tek güncel kaynak kanıtına göre kapat.

## Bağımsız semantik hattı
- [ ] S-225 typed user call resolve.
- [ ] S-271 ambiguous USING fail closed.
- [ ] S-329 unknown routine compile error, DECLARE optional.
- [ ] S-395 task DECLARE optional.
- [ ] S-705 SHADOW policy, karardan sonra parser ve çözümlenmiş çağrı kimliği.

## Her gönderimin zorunlu içeriği
- S ID / varsa alt kapsam
- Eski sürümde kaynak satırı ve neden
- Değiştirilen yalnız **yeni** dosyalar / artımlı diff
- Gözlenebilir kabul örneği; yanlış pozitif negatif retleri
- Takip defterine eklenecek tarihi yeni durum metni
- Diğer implementer ile temas noktası ve kilitli dokunulmayacak dosyalar

**Durum politikası:** Başka sohbetin yürüttüğü testler burada tekrar üretilmez ve doğrulanmadıkça PASS sayılmaz. Doğrudan burada kod denemek şart değildir; mimari görev cevabı kabul edilip kodu uygulayıcı kapatır.
