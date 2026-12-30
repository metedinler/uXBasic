# S-037–S-043 — OOP, EACH ve sorun yönetimi

## S-037 OOP
28 Ekim S-105 arayüz dispatch testi kapanmış; tekrar sanal tablo kodu yazma. S-037'nin başlangıç notlarında varsayılan PUBLIC, null `DIM Class` ve değişken/CLASS çakışma kararı daha sonra çözülmüş. Yalnız `MAGIC_*`/miras/`ME/THIS/SUPER` ve yönetilen ömür kalanlarını S-134 ile birlikte canlı kaynak üzerinden işaretle. `METHOD`/alan erişiminde null referans için çalışma zamanı ve türleme sorumluluğunu ayır.

## S-038 + S-107 EACH
`iterator_lowering.fbs` LIST/DICT/SET/ARRAY/STRING'i farklı yollardan indiriyor. `FOR EACH` snapshot semantiği, `DO EACH`'in kaynağın değişimine verdiği tepki, dizinin gerçek alt sınırı, Unicode kod noktası kararı ve çoklu `IN a,b` biçiminin reddi tek dil matrisi olmalı. S-031 genel iterator altyapısı bağlanınca davranışların hiçbiri değişmemeli. `MIRLower*EachLoop` fonksiyonlarını geçici olarak silme.

## S-039 tarihsel kabul ve S-043 sorun defteri
1. Her S kimliğine: `baslik`, `ilk_bulgu`, `son_dogrulanmis_durum`, `son_olcum_tarihi`, `kaynak_kimligi`, `ilgili_s`, `uygulama_sahibi`, `kanıt_dosya_yolu`, `eski_durum_tarihi`, `risk` ayrımı. Ham metin tarihçe olarak korunur.
2. Aynı S numarası farklı başlıklarda kullanılmışsa (ör. S-118 çift numara) yeni kanonik kimlik/alias kararını koordinatör verir; kaydı silerek veya üstüne yazarak düzeltme yapma.
3. `YAPILDI-DOGRULANDI` en yeni ölçüm kaydı; eski bir başlıktaki `ACIK` kendi başına tekrar açma nedeni değil. Öte yandan sorun numarasının genel başlığı kapalı diye alt kayıt otomatik kapanmaz.
4. Arşivdeki `COMPILER_TODO.md` gibi tarihsel raporlara açık snapshot damgası koy ve güncel S envanteriyle bağla.

## S-040 coverage analizi
`--src` verilen dizinin altı taranmalı. Yalnız `root.rglob('*')` ile depo kökünden docs/test/vendor taranması (`find_project_root`) `--src` sözleşmesini ihlal eder. Uygulayıcı `--src` path normalize etsin, her bulunan yol için `relative_to(src)` güvencesi kullansın, symlink kaçışlarını reddetsin ve tarama sonucunda `effective_source_root` üretsin. `--src` dışına çıkan hiçbir dosya kapsam PASS sayılmasın.

## S-041 FFI
Güncel ABI sürümünün kaynağı tek manifest/simge olsun. Eski `verify_deep_fix_patch.py` sabit `120` beklentisini yeni ABI'ye göre sınıflandır, ama gerçekten ulaşılabilir fallback varsa kaldır veya açık fail-close et. `ExecX64DispatchMixedInvoke` hakkında yalnız eski metne bakarak "halen canlı bypass" deme; çağrı grafiğini gör. Dış DLL ve callback sahipliği S-030/S-134 ile bağlanır.

## S-042 JS runtime
28 Ekim ana kayıt içindeki **son düzeltmede** `runtime/js/common/ux_runtime_core.js` ve gömülü `.fbs` senkronlaştırılmış; eski açık şikâyet tarihsel. Tek kaynak -> `tools/js_runtime/generate_js_runtime_fbs.py` üretim ve hash/eşitlik kapısını koru. Mevcut iki kaynaktan birini sırf daha kısa diye silme; eksik runtime fonksiyonları doğrulanmadan yeniden üretme.
