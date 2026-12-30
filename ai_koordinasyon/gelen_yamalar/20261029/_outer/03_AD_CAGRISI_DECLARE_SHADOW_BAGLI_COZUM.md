# S-225 / S-271 / S-329 / S-395 / S-705: Bağımsız yüksek riskli ad/çağrı çözüm paketi

**Bu bölüm ana S-030 kuyruğunun yerine geçmez.** Fonksiyon semantiği için ayrı uygulayıcıya paralel devredilebilir; esas alınan kaynak 28 Ekim.

## Kararlı kullanıcı kararları
- `DECLARE` isteğe bağlı; bildirilirse imza ve tanım uyumu zorunlu. `DECLARE THREAD/EVENT/PIPE/PARALEL` hedef sözdizimi (S-395), `DECLARE` bulunmadığında bu görevler de tanımlanabilir.
- `FUNCTION Left` gibi yerleşik adlı **küresel** yordam S-288 kapsamında reddedilir; S-288 28 Ekimde `YAPILDI-DOGRULANDI`. Var olan sözcüksel değişken/alan adları serbest.
- `NAMESPACE S` içinde `Left(...)` tanımı ve `S.Left(...)` çalışır. `OF SHADOW` henüz derleyicide yok. S-705 KARAR BEKLİYOR; `SHADOW` otomatik tüm kütüphanelere etkili küresel bir override olarak uygulanmaz.

## S-225 — Tür uyuşmazlığında sessiz 0/çöp değer
**Kök:** `src/semantic/semantic_pass.fbs` içinde `SemValidateCallNodes` çağrı adının boşluğunu ve üye-metot varlığını denetliyor ama sıradan kullanıcı yordamına geçirilen argümanların tiplerini karşılaştırmıyor. Bazı arka uçlar kendi dönüştürme yollarını kullanıyor. Bu nedenle `SUB P(x AS I32): END SUB : P("a")` gibi çağrılar semantik aşamada reddedilmeyebilir.
**Uygulama emri:** Parser ve scope resolution sonrası tek `ResolvedCall` kaydında `target symbol id`, `target kind` (builtin/user/method/ffi/library), `full namespace`, `arg count`, `arg types`, `param direction BYVAL/BYREF`, `return type` tutulur. `SemValidateCallNodes` çağrı aritesini ve her argümanın `AssignCompatible`/explicit-cast politikasını **tüm kullanıcı işlevleri için** uygulasın. Aynı ad başka scope'da olsa da tip diğer işlevden sızmasın. Çağrı önce tanım sonra bile olabilir; `DECLARE` varlığına bağlanmasın.
**Ret:** `P("a")`, `BYREF 2+3`, eksik/fazla argüman; **olumlu:** geçerli nitelikli namespace, yerleşik LEFT, açık cast, overload aritesi, generic signature. Tür uyuşmazlığında AST/MIR/JS/WASM çalıştırılmadan aynı semantik hata.

## S-271 — USING ile iki aynı adlı yordamın sessiz ilk-kazanması
**Kök kanıtı:** `src/semantic/mir_lower_expr.fbs` içindeki `MIRResolveUsingRoutineCall` `USING_ITEM` düğümleri arasında dolaşıp ilk eşleşmenin tam adını döndürür (`Return 1`); ikinci adayın varlığını hiç saymaz. Aynı karar AST/legacy ve type inference aşamalarında merkezi olarak uygulanmıyor.
**Uygulama:** Önce scope/lexical user routine, sonra tek USING adayı, sonra builtin/host politika sırası yazılı sözleşmeye bağlansın; niteliksiz çağrıda eşit öncelikli iki import bulunduğunda `UXB_AMBIGUOUS_ROUTINE` compile tanısı, iki tam namespace adı ve `A.F()/B.F()` düzeltme önerisi verilsin. MIR tarafındaki mevcut ilk-aday fonksiyonu doğrudan çağırmak yerine ortak çözülmüş kimlik kullanılsın. İki USING satırının sırası sonucu etkilememeli.
**Olumlu:** `A.F()` ve `B.F()`, yalnız `USING A`, açık top-level F. **Ret:** iki USING F + niteliksiz F.

## S-329 — Tanımsız çağrının runtime'a kadar kaçması
**Kök kanıtı:** `SemValidateCallNodes` sıradan global çağrının hedefinin mevcut olmasını zorunlu tutmuyor. `src/semantic/mir_lower_expr.fbs` bilinmeyen isimleri arka uçlara bırakabiliyor; interpreter host fallback farklı hata zamanına sahip.
**Uygulama:** Ortak call-binding bittikten sonra çözümsüz `CALL_EXPR`/`CALL_STMT` için `UXB_UNKNOWN_ROUTINE` compile tanısı ver; ancak gerçek FFI host, dinamik import, builtin, method, lambda, function pointer ve library declaration çağrıları yanlışlıkla reddedilmesin. Runtime fallback yalnız açık dinamik çağrı semantiği varsa kullanılmalı. `DECLARE` eksikliğine hata bağlama.

## S-395 — Görev yordamları için isteğe bağlı DECLARE
**Kök:** `src/parser/parser/parser_stmt_decl_proc.fbs` `DECLARE` altında yalnız `SUB/FUNCTION` ayrıştırıyor; `EVENT/PIPE/THREAD/PARALEL` tanımları başka parser'dan (`parser_stmt_event_pipe.fbs`) geliyor.
**Uygulama:** `DECLARE` sonrası dört görev türünü parse et; var olan `ParseNamedSlotHeader` parametre listesi yordamını **bildirim modu** ile yeniden kullan. AST `DECLARE_EVENT_STMT` vb. tiplerini registry/semantic/diagnostics ile tanıt. Bir bildirimin ardından tanım gelirse `TASKIN/TASKOUT/RETURN`, BYREF, namespace, generic ve task result imza uyumu denetlensin. Hiç bildirim yoksa tanım legal kalsın. Runtime node üretme, çünkü DECLARE yürütme değildir.

## S-705 — OF SHADOW / BUILTIN. ayrı tasarım
**28 Ekim gerçek durum:** `S.Left()` ile `Left()` birlikteliği altı hedefte ölçülmüş. `USING S` ve namespace içindeki çıplak `Left()` ciddi motor farkı ve recursive stack overflow üretiyor. `OF SHADOW` parser'da henüz yok.
**Önerilen en düşük maliyetli tasarım:** `OF SHADOW`, yordamın kendi `NAMESPACE`/`MODULE` kapsamına ait *bildirim niteliği* olsun; yeni namespace yaratmasın. Kütüphane dışındaki yalın `Left` yerleşiğe; `S.Left` kullanıcı işlevine bağlansın. `BUILTIN.Left` gelecekte açık ve kararlı yerleşik erişimi; önce S-225/271/329 çözüldükten sonra. `DECLARE FUNCTION ... OF SHADOW` ve eşleşen `FUNCTION` imzasında `shadowFlag` saklanabilir; lexer'daki tüm LEFT,RIGHT alan adlarını KEYWORD yapma. `USING S` ile iki `LEFT` görünür olunca ilk-kazanma değil açık çatışma tanısı veya belirlenmiş namespace önceliği; sessiz yer değiştirme yok.
**Fark:** Bu öneri gerçek global override değil, ayrı ad alanındaki kontrollü ad yeniden kullanımıdır. Same-signature overload ve gerçek override ikinci evre işidir.

## Sıra
1. S-225 (argüman türleri), S-271 (ambiguous USING), S-329 (unresolved routine) = ortak `ResolvedCall` sözleşmesinin üç zorunlu tüketicisi; kod değişikliği tek entegrasyon dalında yapılmalı.
2. S-395 isteğe bağlı görev DECLARE, mevcut görev imza kayıtlarını kullanmalı.
3. S-705 `OF SHADOW`, önceki çözümlenmiş kimlik sistemi üzerinden, namespace davranışı korunarak eklenmeli.

**İmza bazlı overload** zaten S-223 kapsamında 28 Ekimde `YAPILDI-DOGRULANDI`: mevcut sayıya göre overload çözümünü bozmadan tip genişlemesini değerlendir. S-288 kapalı kabulünü tekrar açma.
