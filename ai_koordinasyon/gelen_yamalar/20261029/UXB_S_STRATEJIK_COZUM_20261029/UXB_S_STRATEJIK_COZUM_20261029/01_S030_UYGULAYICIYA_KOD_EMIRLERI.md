# S-030: Açık alt alanların kök nedeni ve uygulanacak kaynak değişiklikleri

**Durum:** KISMEN-YAPILDI-DOGRULANDI. **Öncelik:** S numarası küçük olduğu için ana kuyrukta ilk. 28 Ekim kaynakları native gerçek worker, AST/MIR senkron referans çalışması, `SYNC_ENTER/LEAVE`, `STR_SNAPSHOT`, `__uxb_rt_str_store/release/temp`, `uxclz` owner/generation yapılarını içeriyor. Bunları yeniden tasarlama.

## S030-A — STRING snapshot ömrü, 32 yuvalık halka ve kilit sırası

**Kaynağa dayalı kök mekanizma:** `native/uxb_runtime/uxb_runtime_mir.cpp` içinde `thread_local std::array<std::string, 32> text_ring` ile `hold_text()` ürettiği `const char*` pointer'larını her 32 üretimde yeniden kullanıyor. `__uxb_rt_str_temp()` geçici halkayı kullanır; `__uxb_rt_str_store()` kopyayı bir *yuva adresine* bağlı `OwnedText` olarak tutar. `text_length(src)` ve `std::memcpy(copy, src, n)` sırasında kaynak pointer'ın eşzamanlı yeniden atanması/silinmesi kaynak deposu kilidiyle korunmadıysa mutex'li owned_texts tablosu tek başına yeterli değildir. Aynı OS işçisinde task switching ve diğer işçi tarafından değiştirme olasılıkları da var.

**Mevcut geçitler:** `src/semantic/mir_sync_pass.fbs` fonksiyonu `MIRSyncHandleCall` ve `STR_SNAPSHOT` işlemini `SYNC_ENTER/LEAVE` arasına ekliyor; `src/codegen/x64/mir_x64_task_v2.fbs` `STR_SNAPSHOT` için `__uxb_rt_str_temp` çağırıyor, `MIRX64TaskStoreRaxResult` ile saklıyor. `src/codegen/x64/helpers/x64_codegen_sync.fbs` legacy sahipli kopya deposu için mevcut uyarlama.

**Uygulama emri:** (1) `STR_SNAPSHOT` sonucunun kaynak kilidi bırakılmadan *sahipli* yuvaya `__uxb_rt_str_store` ile kopyalandığını ya da kendisine ait yeterli yaşam süresi olan bir geçici nesne olduğunu kaynaktan izle. (2) Eğer yalnız halka pointer'ı taşınıyorsa sonuç geçicisinin ilk yazımını owned store'a bağla ve son tüketimde **aynı** owner yuvayı release et. (3) Giriş parametresi/RHS/RETURN/PRINT ve dizi/TYPE alanlarında her birinin son tüketimini ayrı kontrol et. (4) `text_length` + `memcpy` okumasını yaparken kaynak depo yeniden yazılamamalı; yalnız `owned_text_mutex` ile tabloyu kilitlemek veri ömrünü garanti etmez. (5) Foreign C `char*` ve NUL içeren yerleşik STRING farklı sözleşmelerdir; `strlen` yalnız foreign fallback için kalsın.

**Kabul örnekleri:** 128 ardışık metin üretimi; eşzamanlı writer yeniden atama + reader snapshot; iç NUL baytı; yerel/global aynı ad; dizi elemanı + TYPE alanı; THROW, RETURN, erken çıkış, çalışan task cancel. `owned_texts` büyümesi ve yanlış yuvadan free negatif olarak raporlanacak. Hedef ilkesi: kaynak kilidi dışında kullanılacak metin kaynak kilidi bırakılmadan bağımsız sahibi olan kopyadır.

**Yasak:** Yalnızca `text_ring` boyutunu 32→1024 büyütmeyi düzeltme diye sunma; bu ömür sorununu yalnız erteler. Global mutex'i kullanıcı CALL/WAIT/JOIN boyunca tutma.

## S030-B — CLASS alias/DELETE/generation ve eşzamanlı pin

**Kök mekanizma:** 28 Ekim planı `uxclz` tutamacı için `high32=slot+1, low32=generation` sırasını kilitliyor. Mevcut tombstone/başlık durumu, başka worker nesne alanını kullanırken `DELETE` gelmesini önlemiyor. Slotun yeniden kullanımı eski alias'ın yeni nesneyi gösterme riskini yaratır.

**Uygulama emri:** (1) `native/` içindeki class-handle codec ve `src/codegen/x64/mir_x64_codegen.fbs` `DELETE_OBJECT`, `src/codegen/x64/code_generator.fbs` `X64EmitDeleteStmt` yollarının işlem sırasını haritala. (2) Nesne kullanım aralığında `try_pin(handle)` işlemi `slot/generation/alive` doğrulasın ve pin sayısını atomik artırabilsin; `unpin` her çıkışta çalışsın. (3) `DELETE` önce `alive` durumunu tek kazananlı kapatsın, yeni pinleri engellesin, canlı pinlerin bitişini beklesin veya güvenli ertelenmiş yıkım protokolü kullansın; kullanıcı destructor'ını depo kilidinin içinde çağırma. (4) İkinci DELETE için çifte destructor/free üretme; alias, SELF/THIS, dönüş nesnesi ve nesne alanı yolu aynı semantiğe uysun. (5) Şema mevcut codec/owner/generation verisini genişletsin; yeni ABI'yi gerekçesiz icat etme.

**Kabul:** Eşzamanlı alan okuması ve DELETE; eski alias + yeni nesne; tekrar DELETE; destructor tam bir kez; RETURN ve exception/cancel cleanup; jenerasyon taşma koşulu. CLASS S-146 paylaşım yasağı bu ömür kabulünden önce kaldırılmayacak.

## S030-C — Hata/iptal/FINALLY/kilit temizliği

**Kök mekanizma:** Kaynaktaki `SYNC_ENTER/LEAVE`, `LOCK_ENTER/LEAVE`, sahipli STRING ve CLASS referansları normal akışta serbest bırakılabiliyor; ancak THROW/RETURN/EXIT, kısmi ifade hatası, CANCEL ve nested FINALLY yollarında aynı temizlik dizisinin çalıştığı bütünleşik tek sözleşme yok.

**Uygulama emri:** Her fonksiyon/görev için cleanup kayıt yığını (kilit, sahipli metin yuvası, pinlenmiş nesne, geçici dizi, açık kaynak) çıkar. IR normal bitiş/RETURN/THROW/CANCEL için aynı cleanup yürütücüsüne dallansın; her kaynak exactly-once bırakılmalı. TRY/FINALLY içinde yeniden THROW ve iç içe görev geçişinde ikinci kez release'ı önleyen durum bayrağı olmalı. `STATIC_INIT` tek kez yapılacak ve başarısız başlatma yeniden giriş/uyandırma politikasını açıkça tanımlamalı. Mevcut MIR temizleme yollarını genişlet; paralel ikinci cleanup çerçevesi oluşturma.

**Kabul:** THROW while locked, cancellation while waiting, nested FINALLY, erken RETURN, tekrar lock/release ve iki worker; her kaynak için açma-kapama sayısı izlenebilir.

## S030-D — FFI ve gerçek JS/WASM Worker

**Kök mekanizma:** Native worker koşusu mevcut; JS/WASM için senkron yorumlayıcı sonucu gerçek eşzamanlılık kanıtı değildir. FFI'ya taşınan STRING/CLASS/ARRAY pointer'ının ömrü/direction/call ownership bilgisi eksikse dış DLL veri ömrünü bozabilir.

**Uygulama emri:** FFI argümanlarında IN/OUT/INOUT ve owner/borrowed ayrımını mevcut manifest/ABI10 kaydına bağla. Özellikle BYREF kaynağın pin olmadan native çağrıya verilmesini reddet veya pinle. JS Node Worker ve browser Worker; WASM shared-memory/atomics varsa gerçek yetenekle sağla, yoksa hedefte fail-closed tanı üret. Worker'a geçişte doğrudan mutable heap pointer geçirme; transfer/clone/shared-depo sözleşmesini açıkla. `JOIN` dönüşü ve exception/iptal sahipliği aynı semantiği taşısın.

**Kabul:** Worker id / gerçek overlap, sleep/await etkisi, 2+ worker, shared mutasyon ve deterministic shutdown, FFI kontrollü reentrant çağrı.

**Kapanış şartı:** Bu dört ana alt kapsam yalnız hedeflenen sırayla ve birbirine bağımlılığı korunarak kapatılır; S-030 ana kaydı altı motorun tümünde bir anda kapatılamıyorsa kapsamına göre kısmi kalır.
