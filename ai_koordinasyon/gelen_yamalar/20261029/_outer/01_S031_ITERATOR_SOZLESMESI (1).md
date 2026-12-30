# S-031 — Genel Iterator ABI: doğrudan uygulanabilir mimari karar

## Kaynağın bugünkü gerçeği
`src/common/iterator_contract.fbs` yalnız `ARRAY`, `STRING`, `OBJECT`, `ITER_CREATE`, `ITER_NEXT`, `ITER_CLOSE` sabitlerini taşır. `src/semantic/iterator_lowering.fbs` içinde beş ayrı yol çalışır: `MIRLowerArrayEachLoop`, `MIRLowerStringEachLoop`, `MIRLowerListEachLoop`, `MIRLowerDictEachLoop`, `MIRLowerSetEachLoop`. Liste döngüsünün `FOR EACH` kolunda `LIST_NEW/LISTGET/LISTADD` ile açık snapshot kopyası alınır; sıradan döngüde doğrudan handle kullanılır. `src/semantic/mir_lower_stmt_core_split.fbs` beş ayrı indiriciyi sırayla dener. Bu altyapı **silinmeyecek**.

## Kilitlenecek davranış sözleşmesi
- `CREATE(source, policy)` bir kaynak referansı ve kayıtlı yaşam hakkı yaratır; başarısızlıkta kaynak üzerinde değişiklik olmaz. `policy` iki enum: `SNAPSHOT` (FOR EACH için mevcut koleksiyon davranışını koru), `LIVE` (ancak dilde önceden tanımlıysa ve mutasyon güvenliğine uygunsa). Hangi türün hangi politikayı kullandığı veri matrisiyle sabitlenecek; genel iterator, özel yolların davranışını kendiliğinden değiştirmeyecek.
- `NEXT(handle)` yalnızca `(hasValue, value)` döndürür. `hasValue=0` ile `value=0`, `""`, NULL birbirine karışmaz. Opsiyonel indeks 0 tabanlı mantıksal öğe sırasıdır. STRING/WSTRING için S-107 gereği Unicode kod noktası üzerinden sayılır, UTF-8 byte veya JS UTF-16 code unit üzerinden değil.
- `CLOSE(handle)` **idempotent** olmalıdır; ikinci çağrı güvenli no-op. Döngü normal bittiğinde, `EXIT/RETURN/THROW` veya iptal olduğunda tam bir kere kaynak serbestliği sağlanmalı. `CLOSE` snapshot/iterator kaynağını bırakır ama kaynak koleksiyonun asıl yaşamını sonlandırmaz.
- Mutasyon: `FOR EACH` zaten snapshot alan koleksiyonlarda dolaşım değişmez görünüm sunar. Canlı dolaşımda mutasyon epoch uyuşmazsa deterministik hata veya türün resmi kuralı uygulanır; sessiz yanlış eleman yok. S-030 owner/generation mekanizması ile ilgili ömür kontrolü ortak olmalı.

## Uygulama: üç kademe
**K1 (riski en düşük):** `iterator_contract.fbs` içinde **yürütücüden bağımsız iterator yetenek matrisi** (ARRAY/STRING/LIST/DICT/SET/OBJECT, snapshot? element type? owner?) ve `uxb: unsupported iterator provider` tanısı tanımlansın. Mevcut lowering hiç değişmez. OBJECT için olmayan generic dispatch sanki varmış gibi kabul edilmez.

**K2:** İşlev kimliği ve tür bilgisi olan semantik iterator bağı çıkarılsın (ör. `UXBIteratorBinding`), `MIREachSingle*Info` sonuçları bu bağa dönüştürülsün. Beş ayrı lowering aynı sözleşmeden uygun provider'ı seçsin. İlk sürümde eski MIR `LOAD_INDEXED`, `CALL LISTGET`, `JZ`, `JMP` üretimi korunabilir. **Yeni MIR opcode zorunlu değil**. `FOR EACH` snapshot kolunda `LIST_NEW` sonucunun kullanıcı koduna sızmayan yaşamını analiz et; geçici koleksiyon kaynaklarının kesin kapanışı gerekiyor.

**K3 (ancak K2 sonrasında):** `MIR_ITER_CREATE/NEXT/CLOSE` eklemeye karar verilecekse opcode registry/JSON/MIR interpreter/native/JS/WASM hep birlikte ve aynı ABI imzasıyla yapılacak. Web hedeflerinde gerçek sağlayıcı yoksa fail-close. PATCH-5 içindeki kopya JS dallarını körlemesine taşımayın. OOP `MAGIC_ITER` / generic `CHAIN/ZIP` ancak provider ABI tamamlandıktan sonra.

## Negatif ve sınır örnekleri
- Boş liste: NEXT hiçbir değer döndürmez; değer=0 olan tek elemanlı liste: NEXT 1 kayıt üretir.
- Gövdede listeye ekleme: `FOR EACH` snapshot politikasına göre başlangıçtaki öğeleri dolaşır.
- İç içe iki iterator birbirinin cursor ve yaşam süresini değiştirmez.
- UTF-8 çok bayt ve JS surrogate pair karşılığı tek karakter olarak sayılır; indeks mantıksal karakter sırasıdır.
- `RETURN`, `THROW` ve görev iptalinde geçici koleksiyonlar açık kalmaz.
- İkinci `CLOSE` hata üretmez; geçersiz veya sahibi bitmiş handle ile `NEXT` temiz tanı verir.

## Bağlı S kayıtları
S-031 ana ABI; S-038 koleksiyon paritesi; S-107 Unicode ve çok kaynak; S-134 nesne sahipliği; S-135 genel iterator; S-030 görev ömrü. Bunları **tek kayda birleştirmeyin**: her birinin kendine özgü kabulü kalsın.
