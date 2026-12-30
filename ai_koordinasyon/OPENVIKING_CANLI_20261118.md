# OpenViking yerel servis onarımı — 18 Kasım 2026

Sahip: Codex `p13_liveness_deneti` alt görevi; ana ajan compiler test/derleme sahibidir. Son kullanıcı talimatıyla mevcut OpenViking kurulumunu işler hale getirme görevi alındı. Yeni AI ortamı kurulmaz, compiler kaynakları/testleri değişmez, tam indeks veya ücretli sağlayıcı/model eğitimi başlatılmaz.

Başlangıçta MCP `openviking_status` localhost:1933 bağlantı hatası verdi ve 1933 dinleyicisi yoktu. Mevcut OpenViking 0.2.6 Python kurulumu, CLI 0.2.1, `.openviking/ov.conf` ve `openviking_workspace_uxb` seçiliydi. Yerel Ollama 127.0.0.1:11434 üzerinde çalışıyordu. Config yerel all-minilm/384 boyut gömme kullanıyor; VLM sağlayıcısı yapılandırılmamış. Kimlik bilgileri raporlanmaz.

Servis açılmadan önce mevcut 5.744 dosyalık, 40.032.291 baytlık kaynak/vektör deposu `.patch_backup/openviking_20261118_prestart/workspace` altına, configler aynı yedek köküne korunuyor. Her dosyada kaynak/yedek SHA256 eşleşmesi doğrulanır. Eski depo silinmez veya yeniden oluşturulmaz.

Canlı sağlık/sorgu sonucu ve nihai kanıt bağlantısı iş tamamlandığında bu dosyanın altına eklenecek. Bu başlangıç kaydı servis çalışıyor veya indeks güncel anlamına gelmez. Kaynak anlık görüntüsü sabitlenmeden tam yenileme yapılmayacak.

## Tamamlandı — servis ve sorgu kapısı

Servis PID31496, yalnız127.0.0.1:1933 ve tekworker ile sağlıklı. `/health` ve observer/system HTTP200. context5719vektör; kuyrukpending/in-progress/errors0. MCP üzerinden status/ls/find/grep gerçek eski kaynakları döndürdü. Çok kelimeli find sarıcı argüman hatası ve yanlış `--topk` seçeneği ayrıca bulundu; yedeklenmiş mevcut bridge native CLI ve `--node-limit` ile düzeltildi. Yeni dosya kurulu MCP SDK'sıyla gerçekbackend üzerinde status/ls/multiwordfind(topk3)/grep/tree 5/5 geçti. Host'un eski bridge süreci reload edildi denmedi.

Yedek5744dosya/hash eşleşti. Tam reindex, resource ingestion, modeltraining ve ücretliAPI yok. Root'un compiler kaynakları, testleri ve çalışma süreçlerine dokunulmadı. Güncel kaynak snapshot'ı sonrası güvenli yeni resource/staging komutu ve ayrıntılar: `doc/tasarim/UXB_OPENVIKING_CANLI_20261118.md`. Ham operasyonel kanıtlar `doc/tasarim/UXB_OPENVIKING_20261118_KANIT/`; ana JSON `LIVE_HTTP.json`, SHA256 `7c365755d388f362a7cbbc0e362444df4d3f72dfb34856bce6de71432df7f3f3`. Eski5–6Kasımresource'lar güncelcompiler bilgisi sayılmadı.

## Sonraki yetkili aşama — küçük v1 delta alındı

Root'un yeni talimatıyla yalnız965.740bayt SHA manifestli `guncel_delta_20261118` alındı: yeniURI `viking://resources/uxb_delta_20261118_b3308ee17e61`,37resource,36sonrakiCLI/36exit0,queueerror0,6194vector. Başlangıç7/7productionSHA ve36/36payloadSHA eşleşti. YeniURI içinde helper832ac5 hash'i, fonksiyon tanımı ve yeni `branchIndex` gövdesi gerçekgrep ile getirildi; scoped semanticfind de çalıştı.256MiB diskguard ihlali yok; minyaklaşık4,7GB. Eskiresource/modelweights/compileralanı değiştirilmedi.

Root, CLI77a/privatehost tamamlandıktan sonra productionfreeze'i kaldırdığını ve kaynak sahibinin yeni JS düzeltmesine başladığını bildirdi. Son kontroldeki JS hash farkları bu sonraki yetkili geliştirmedir; v1 tutarlı frozen snapshot olarak korunur, bütün canlı kaynak güncel diye sunulmaz. Helper832ac5 aynı. Sonraki JSfreeze için root'tan v2delta bildirimi bekleniyor. Ayrıntı/hashler kendi raporumuzda; son kanıt `DELTA_FINAL.json` SHA256 `829cee21af25232d2bfe0949b06f1cb253c8a46f69e5f49b472974e00e4507c0`.

## V2 güncellemesi tamamlandı

YeniJSfreeze a3e0909... için725.261bayt v2delta ayrı `viking://resources/uxb_delta_20261118_v2_ada9d54baad9` URI'sine alındı:33/33exit0,queueerror0,6538vector.4JS+helper832 kaynakSHA başlangıç/alım/sorgu/finalde aynı. `internalFunctions` ve `resolveUserRoutine` ctor/method/dtor gövdesi exactgrep ile, ilgili iki chunk scopedsemanticfind ile getirildi. Bu kaynak retrieval kabulüdür; yeniCLIruntimePASS değildir. V1korundu, modelağırlığıeğitilmedi,256MiBrezerv ihlali yok.

Host eski bridge çokkelimelifind hatası hâlâ mevcut; destekli agentçağrılabilir per-server reconnect bulunamadı. Hiçbir app/LLM/servis yenidenbaşlatılmadı; nativeCLI ve mevcutdüzeltilmişbridge'in bağımsızSDKbağlantısı çalışıyor. Ayrıntı kendi raporumuzda. Sonkanıt `DELTA_V2_FINAL.json` SHA256 `94f9c3bce7379ccc4e0fa30cf7f20ba22e040dc7d76292064638f249cd0791b8`.

## Son V3 kabulü

C4fingerprint kaynağı için510.796bayt v3delta ayrı `viking://resources/uxb_delta_20261118_v3_724dae61b0af` URI'sine alındı:41/41exit0,queueerror0,6827vector. CFFI931 live/pins/ertelenmişunload ve JSONbridge3a7 function.return_type gövdesi gerçekquery ile getirildi. Katmanlı11kaynakharitası canlıSHAfark0; helper832/4JSaynı. RootP13c/S227runtimekanıtları ayrı hashli datedproof; recordreturn desteklenmiyor. Root'un sonraki3rapor/eğitimnotu güncellemesi snapshotsonrası diye ayrı kaydedildi; paket tekrar oluşturulmadı.

Sonpointer `doc/tasarim/UXB_OPENVIKING_20261118_KANIT/LATEST_RESOURCE.json`; SHA `a3e51dd9901fd277b0f3a0da9cb38d2ecc093bdeacadcd1c1ba9ed70d3750d40`. Finalkanıt `DELTA_V3_FINAL.json` SHA `5923f6ed343fdfb054b9615603e87fe42584b3baa4f8edaef41c4af45f0877b8`. Aktifingest süreci yok; servis devam ediyor, eskihostreloadsınırı/nativefallback açık. Modeltraining/fullindex/restart yok.

## En son V4 ve yorum eki tamamlandı

V4/6370paketi yeni `viking://resources/uxb_delta_20261118_v4_22d6ed91a3e5` altında29/29; güncel7ddyorumkaynağı ayrı `viking://resources/uxb_comment_clarification_20261118_7dd25b02ba6a` altında3/3alındı. Queueerror0,7084vector. declaredResultType/declared_type, bridgekoruma/TypeIsKnownearlyreturn ve düzeltilmişbaretags açıklaması gerçekquery ile getirildi. Ürünimport/layout/recordexecution kapıları açık;9dcdexportkanıtı ayrıhashli. Yorum eki için runtimeTestedExactSha=false/tested7c0reference korunur. Eski paketlere yazılmadı.

LATESTpointer13canlıkaynağıeşliyor; SHA `d7de1484111d75e6634c0622e6720029eba42bc2e9d837ac9be5b72d4bc30a1a`. ÖncekiV3pointer `LATEST_RESOURCE_V3_C4.json` olarak aynıbyte'larla korundu. FinalV4kanıtSHA `50d265bfeafc13df655b46f53dfe1a386347bd0ba8697795ddc23ce69e93b33e`. Aktifingest yok; nativefallbackçalışır,hostreloadsınırı açık. Yeniiş açılmadı; operasyonel dosya/servis işlemleri burada durdu.
