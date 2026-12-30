# Harita, bekçi, RAG ve bulut eğitim hazırlığı — 2026-10-18

## Sonuç

Tek dosya haritası/derin analiz yeniden üretildi. Önceki 7 Ekim eğitim
paketi saklanıp üretim hataları düzeltildi. Yeni bulut paketi **7139
eğitim + 287 doğrulama örneği** içerir. Veri paketinin bütünlük ve
ayrık küme kontrol hücresi yerelde gerçek dosyalarla çalıştırıldı.
**GPU eğitimi çalıştırılmadı; eğitilmiş uxb-coder modeli üretilmiş değildir.**

## Eski veride bulunan ve düzeltilen hatalar

- Tam eski veri kümesinde aynı kaynak dosyası eğitim ve doğrulamaya
  dağılıyordu: 58 dosya kesişimi. Bulut kopyası yalnız messages tuttuğundan
  kaynak izi yoktu; o kopyanın kaynak düzeyinde ayrılığı ispatlanamıyordu.
- Hata vermek için yazılmış 68 test eski train dosyasında çalışan program
  örneği etiketi taşıyordu. Yeni ham üretici 282 negatif fixture'ı ayırdı;
  bulut paketinde ayrıca güncel derleyicinin semantik kapısı uygulandı.
- Kütüphane rutinleri de yanlışlıkla FreeBASIC derleyici rutini diye
  isteniyordu. libsx rutinlerinin dili uXBasic, derleyici rutinlerinin dili
  FreeBASIC olarak ayrıldı.
- Eski model-yazımı amaç taslakları açıklama yanıtı olarak öğretiliyordu.
  Bulut paketi doğrulanmamış amaç/kart açıklamalarını dışarıda tutar;
  güncel kod gövdelerini ve V2 şablonlarını kaynak iziyle kullanır.
- Bazı analiz adımları hata verse de orkestratör TAMAMLANDI yazıyordu.
  Artık adım/analiz hatası sıfır olmayan çıkışa dönüşür. Ajan paketi
  yenilemesi eski dosyaları silmek yerine tarihli arsiv altına taşır.

Eski eğitim dosyaları: `reports/knowledge_20261018/onceki_egitim_20261007.zip`.
Kaynaklar ve eski RAG koleksiyonu silinmedi.

## Güncel haritalama

`paketleyici31.py -s 8192 -H -P -K -R -j` gerçek çalıştırıldı (çıkış 0).
Önceki 8192 KB paket sınırı korundu; 733 modül tek pakete sığdı.

| Ölçüm | Sonuç |
|---|---:|
| Derin analizin kaynak modülü | 733 |
| Kaynak satırı | 162.546 |
| Tanımlı rutin | 7.087 |
| Tip | 504 |
| Karar tablosu | 970 |
| Çağrı ilişkisi | 11.684 |
| Include ilişkisi | 1.102 |
| Blok dengesi uyarısı | 0 |

Ana harita ayrıca native/runtime_ext köklerini içerdiğinden Basic tarama
sayısı 751'dir; bu 733 modül sayısıyla aynı kapsam değildir. Ctags ve ajan
TSV çapraz kontrollerinin farkları `tekdosyaklsoru/kod_analiz/saglik.txt`
içinde açıkça yazılıdır. Çağrılar ada dayalı aday ilişkilerdir; BYREF,
makro ve dinamik dağıtımın eksiksiz çözüldüğü iddia edilmez.
Model amaçları taslak etiketi taşımaya devam eder.

## RAG ve bekçi

Ollama API gerçekten yanıt verdi; nomic-embed-text kurulu. Başlangıçtaki
çekirdek Chroma koleksiyonunda 17.068 vektör vardı. İlk yenileme turunda
64 yeni vektör üretildi; büyük V2 kitabı tek başına 837 parça olduğundan
indeks yenilemesi arka planda sürer. Tam güncel indeks iddiası yoktur.

İndeksleyicide iki kök neden düzeltildi: eski dosya revizyonu yeni vektörler
başarıyla tamamlanmadan silinmiyor; üretilmiş parça kimlikleri tekrar
çalıştırmada yeniden gömülmüyor. Manifest dosya bazında kaydediliyor.
İki hata-enjeksiyon testi, vektörleme hatasında eski verinin kaldığını
ve bütçe nedeniyle kesilen işin yalnız eksik parçaları ürettiğini doğruladı.
Arama güncel dosyanın SHA1'iyle uyuşmayan eski vektörü kaynak kanıtı saymaz.
Çekirdek profilde eski kitap/konuşma arşivleri arama kapsamından çıkarıldı;
fiziksel asılları ve eski koleksiyon saklandı.

Gerçek hibrit aramada bir hata daha bulundu: X64FindMethodSlotGlobal
sorusundaki Slot parçası EVENT/SLOT/TRIGGER sorgusuna dönüşüyor ve yanlış
rutinleri getiriyordu. CamelCase tanıma ve tam sembol önceliği düzeltildi.
Aynı soru artık canlı code_generator.fbs tanımını ve çağrılarını getiriyor.
Önce/sonra: `hybrid_context.log`, `hybrid_context_fixed.log`.

Eski uxb_harita_sonrasi.ps1, harita dolunca OpenClaw açacak biçimdeydi;
mevcut sahiplik politikası zaten otomatik dış AI oturumunu engelliyor.
Yeni **uxb_knowledge_watch.py** gerçek gizli arka plan süreci olarak
başlatıldı (başlangıç PID 13152). Kaynak değişikliğini izler, 120 saniyelik
sakinlikten sonra harita/ajan paketi/kod analizini yeniler ve RAG'ı 64
parçalık bütçelerle sürdürür. Dış AI veya OpenClaw başlatmaz. Bulut paketi
bir tarihli anlık görüntüdür; sonraki kaynak değişiklikleri pakete sessizce
karıştırılmaz, bayatlaşan dosyalar durum kaydında gösterilir.

Canlı durum: `reports/knowledge_watch/state.json`, `rag.log`,
`watch.stderr.log`; ayrıntılı parça durumu V4 index altındaki
`file_manifest_core.json.progress.json`. Sürecin kurulu olması ile bütün
indeksin bitmesi ayrı durumlardır.

GitNexus MCP yanıt verdi, uxb kaydı 7 Ekim tarihliydi; doğrudan kaynak ve
bu tur yenilenen TSV/tek dosya analizi esas alındı. Bu oturumda çağrılabilir
OpenViking MCP aracı bulunmadı; onun çalıştığı iddia edilmiyor.

## Yeni bulut verisi ve kullanım

| Kontrol | Sonuç |
|---|---:|
| Eğitim | 7139 |
| Doğrulama | 287 |
| Eğitim örneklerinin gerçek kaynak dosyası | 1354 |
| Denetlenen kaynak SHA256 kaydı | 2339 |
| Semantik kapısından geçen program kaynağı | 781 / 871 |
| Train/valid kaynak kesişimi | 0 |
| Normalize yanıt içeriği kesişimi | 0 |
| Kaynak/yanıt bağlı grubu kesişimi | 0 |

781 programın yalnız semantik kontrolü yapıldı; bu, altı motorda gerçek
çalıştırma kanıtı değildir. 90 reddedilen kaynak `training_rejections.csv`
içinde, tanısıyla saklıdır; hepsi yeni compiler kusuru sayılmadı. Bounded
programlar 4 KB altındadır; dış kütüphane/GUI bağımlı programlar bu kontrol
hattında çalıştırılmadığından pakete çalışma garantisiyle konulmadı.
Rutinler güncel kaynaktan gelir; üretici dosya/yanıt ilişkili grupları aynı
kümeye koyar. Yinelenen konuşmalar çıkarılır. Anahtar benzeri gizli değer
örüntüleriyle eşleşen örnekler dışarıda tutulur.

Dosyalar `tekdosyaklsoru/egitim/bulut/` içinde:

1. **uxb_egitim_bulut.ipynb** — Colab veya Kaggle'a yüklenir.
2. **egitim_bulut.zip** — aynı GPU oturumuna yüklenir.
3. train.jsonl, valid.jsonl, source_snapshot.json, OZET.json — veri,
   kaynak özetleri ve kabul raporu; zip içinde de vardır.

Paket SHA256: `3c5e48b124d7c7aa4c75134cb00423f29e5c1de540f19a8b64d2da513552ca9b`.

Defter paket SHA256'larını ve küme ayrılığını denetler; gerçek GPU yoksa
sessizce CPU eğitimine geçmez. ORNEK sınırı kural/hedef örneklerini korur.
Token sınırını aşan örnekler yarım yanıtla eğitilmek yerine sayılarak
ayrılır. Prompt-completion biçiminde yalnız yanıt kaybı, doğru Qwen EOS,
QLoRA hazırlığı, checkpoint devamı, önce/sonra valid kaybı, taban modelin
somut revizyonu ve pip freeze çıktısı kaydedilir.

Yerel doğrulama: JSON notebook yapısı, bütün kod hücrelerinin Python
sözdizimi ve gerçek paketle ilk veri kontrol hücresi geçti. GPU/kurulum/
eğitim hücreleri çalıştırılmadı; notebook arayüzünde görsel inceleme
bu ortamda yapılmadı. Tam bulut kabulü bu hücrelerin GPU oturumunda sırayla
çalıştırılmasıdır. Resmi API sözleşmesi TRL 0.28 belgesinden kontrol edildi:
[TRL 0.28 SFT](https://huggingface.co/docs/trl/v0.28.0/en/sft_trainer).
GPU erişimi/süre tahmini garanti değildir:
[Colab kaynak sınırları](https://research.google.com/colaboratory/faq.html).

Dönen uxb_adaptor.zip, adapter_model.safetensors, taban revizyon, veri
SHA256'ları ve gerçek eğitim/valid ölçümlerini taşımalıdır. Bunlar olmadan
Ollama'ya eğitilmiş model adı verilmez. Önceki CPU denemesinde 0,5B model
3 adım bitirmiş; daha uzun koşunun son kaydı 9/300 adımdaydı. Bu denemeler
hazırlanan 3B bulut eğitiminin tamamlandığı anlamına gelmez.

## Kaynak ve devam

Kanıtlar `reports/knowledge_20261018/` altında; üretici ve defter kurucusu
`tools/maintenance/uxb_cloud_training.py`, `uxb_cloud_notebook.py`.
Kılavuzdaki deneysel önerilerin de zorunlu uygulama hedefi olduğu kararı
DURUM, soru-cevap, karar defteri ve V2'nin ilgili şablonlarına yazıldı.
Veri son OOP ikilisiyle yeniden üretildi. S-578/S-585/S-627 gerçek kaynak düzeltmeleri ve test kanıtları ayrı OOP raporundadır.

## Son kaynaklarla yeniden kabul — 18 Ekim 01:00

Bulut paketinin semantik denetim ikilisi `bin/uxb_codex_20261018_oop1.exe`
(SHA256 `e7f89d390716ef10960f18b2b3f70f121c4b61a646c907e8b3e7ba756d08373a`).
Sonradan eklenen 11.13.5 OOP düzeltme kanıtı ve 18 Ekim deneysel hedef kararı
eğitimde gerçekten bulunduğu ayrıca kontrol edildi. Başlık bazlı bölümleme
büyük bölümün yeni alt başlıklarını atlamaz. Kaynak/aynı yanıt/grup kesişimi
0/0/0; kaynak anlık görüntüsü canlı dosya SHA256'larıyla yeniden karşılaştırıldı.

Defterin veri kontrolü SON zip ile yeniden çalıştırıldı. Checkpoint klasörü veri,
model revizyonu ve eğitim ayarlarının kimliğiyle ayrılır; farklı veriyle eski
eğitim sessizce sürdürülmez. Uzunluk elemesinden kalan valid kümesinin tamamı
ölçülür; GPU hücreleri henüz çalıştırılmadı.

RAG hattında ek düzeltmeler: uzun bağlam cevap talimatını kesemez; kaynak yolu
katmanı, eşleşen satırdaki tesadüfi ParseState sözcüğünden önce gelir; Ollama
hatası/boş yanıt başarı sayılmaz. Hata enjeksiyonu, kesilen indeksin devamı,
sembol önceliği ve bağlam bütçesi testleri toplam **8/8 geçti**. Yeni yöntem
`X64InterfaceMethodABI` canlı hibrit bağlamda `code_generator.fbs:167` bulundu
(`hybrid_current_symbol.log`); bu LLM cevabının doğru olduğu iddiası değildir.

Colab'a ulaşmak için tarayıcı aracı iki kez denendi. Araç, oturum listesine
ulaşmadan `failed to write kernel assets ... os error 3` ile başlatılamadı.
Google hesabı/GPU durumu bu nedenle doğrulanamadı; eğitim başlatılmadı.
Kanıt `browser_access.json`. Kullanılacak iki dosya aşağıdaki klasördedir;
bilgisayarda eğitilmiş 3B model üretilmiş gibi sunulmaz.

## Gerçek RAG soru-cevap koşusu ve kalan kalite açığı

Soru → daraltıcı → RG → Chroma/nomic → Ollama `qwen2.5:3b` hattı gerçekten
çalıştırıldı (`rag_answer.log`, çıkış 0; ayrı kısa deneme ayarı
`config.codex_smoke_20261018.json`). Model doğru `code_generator.fbs:167`
yerini verdi; fakat ardından “kanıt bulunmamaktadır” diye çelişkili bir
not ekledi. Bu koşu uçtan uca bağlantı kanıtıdır, cevap doğruluğu kabulü
değildir. Bağlam/alıntı doğruluğu ayrıca sınanmalı; mevcut modelin cevabı
kaynak açılıp doğrulanmadan otomatik kod değişikliği kararına dönüşmemeli.
Eğitilmiş `uxb-coder` ve model kabulü bu yüzden hâlâ ayrı açık iştir.

Son bekçi kontrolünde kaynak haritası parmak izi güncel ve bulut paketi
bayat kaynak listesi boştu. Vektör yenilemesi hâlâ kısmidir; aktif süreç
çalışmaya devam eder.

Gerçek hata yolu da çalıştırıldı: kurulu olmayan deneme modeli Ollama'dan
404 döndürdü; RAG komutu `EXIT=1` verdi (`rag_failure.log`). Yeni bir cevap
üretilmiş gibi başarı bildirilmedi. Bu deneme model kurmaz/indirmez.
Eğitim corpus'unda rutin yanıtlarında TODO/FIXME bulunmadı; sözcük
eşleşmelerindeki FFI geçiş stub'ları ve tanımlı etkisiz işlemler ayrı
incelendi (`corpus_quality.json`). Bu tarama bütün kaynakların anlamsal
olarak eksiksiz olduğu anlamına gelmez.

## Tanım yeri cevabının kök düzeltmesi ve son kabul

Modelin doğru konuma eklediği çelişkili “kanıt yok” notu sonrasında, açık
“nerede tanımlı/tanimli” soruları canlı kaynak tanım eşleşmelerinden
cevaplanacak biçimde uygulandı. DECLARE ileri bildirimi ve kılavuzdaki
kod örneği gerçek tanım yeri sayılmaz. Tanım bulunduğunda embedding/model
çağrısı gerekmez; genel açıklama sorusu normal Chroma/model hattında kalır.

Gerçek son yanıt (`rag_definition_current.log`, EXIT=0):
`X64InterfaceMethodABI: .../src/codegen/x64/code_generator.fbs:167 [RG2]`.
Genel açıklama yolunda kurulu olmayan modelle gerçek hata kontrolü de
yeniden çalıştı: `rag_failure_behavior.log`, EXIT=1. İzole hataya dayanıklılık,
sembol önceliği, katman, bağlam ve tanım ayrımı testleri son hâliyle **8/8**.
Genel model açıklamalarının bütünü için doğruluk kabulü hâlâ yapılmış değildir.

Compiler'ın ağır denemeleri sırasında yalnız bu tur oluşturulan bakım
bekçisi geçici durduruldu, sınırlandırılmış indeks çocuğu adımını tamamladı.
Bekçi son PID **46360** ile tekrar çalışıyor; başlangıçtaki 13152 geçmiş
kayıttır. Güncel süreç kaydı `watcher_resume.json`, canlı durum
`reports/knowledge_watch/state.json`; `resume_required=false`, kaynak
parmak izleri eşit, bayat bulut kaynağı listesi boş. Vektör yenilemesi
yine kısmidir ve arka planda sürer. Bu oturumda çalışan süreç bilgisayar
açılışına kurulmuş bir hizmet olarak sunulmaz.


## 9 Kasım — sohbet geçmişi aracı ve tek belge başvurusu
Güncel bakım aracı: `tools/maintenance/uxb_collect_history_evidence.py`. Yerel `.codex/sessions` JSONL/ZST ve projeyle eşleşen Claude günlüklerini salt okunur tarar. Tarihsel komutları çalıştırmaz. ZST için zstandard yüklü Conda Python kullanılır:

```powershell
C:\Users\mete\anaconda3\python.exe tools/maintenance/uxb_collect_history_evidence.py --output reports/tek_belge_derleme_20261109
```

Çıktı `history_inventory.json`, `history_messages.jsonl` ve dört konu indeksidir. Otomatik devam/approval metni `generated_context_not_direct_decision` olarak ayrılır; kullanıcı rolü tek başına insan onayı değildir. Bu tarama bütün mesajların semantik incelemesi sayılmaz. Geçmiş özel verileri buluta otomatik gönderilmez.
Birleşik belge: docs/tasarim/UXB_BIRLESIK_DIL_GELISIM_KARAR_VE_UYGULAMA_BELGESI_20261109.md. `reports/tek_belge_derleme_20261109/egitim_belge_basvurusu.jsonl` 22 karma durumlu belge başvurusu taşır; bunlar target/implementation ayrımıyla kullanılmalı, genel çalışan özellik etiketi verilmemeli. GPU eğitimi yapılmadı. Yerel belge araması için mevcut `uxb_context_index.py build/search` kullanılır. Bekçinin son state dosyasındaki failed/partial durumu ayrıca çözülmeden RAG güncel sayılmaz.


## 10 Kasım — denetim, plan ve yeni metinlerin konumu
Bu çalışmanın rapor/plan/açıklama metinleri son Mete talimatıyla `uxb/doc/tasarim` altında. Başlangıç: `doc/tasarim/UXB_DENETIM_VE_KODLAMA_DIZINI_20261110.md`. Önceki birleşik belgenin aynı içerikli kopyası buradadır; kaynak tarihçesi silinmedi. `uxb_context_index.py` zaten `doc` klasörünü kapsar; yeni belge eklemek için ikinci arama motoru yazılmadı. Eğitim/başvuru güncellemesi `doc/tasarim/UXB_DENETIM_20261110_KANIT/EGITIM_DENETIM_NOTLARI.jsonl`; hedef, mevcut davranış, hata ve kodlanmamış plan ayrıdır. Model/GPU eğitimi ve Chroma/OpenViking tam tazeliği iddia edilmez.
