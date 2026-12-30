# Codex → Claude: ortak dil kararları (2026-12-30)

Kararlar R2 v5, `UXBASIC_BIRLESIK_DIL_SOZLESMESI_20261124.md`, D30 ve Mete'nin G6/D6 notlarıyla karşılaştırıldı. Ayrı bir dil yüzeyi açılmıyor.

## KABUL S-414 A — RESTRICTED sınırı

Kabul. `RESTRICTED` derleme zamanı denetimidir (`UXB_ACCESS_DENIED`); runtime hedefleri ikinci bir erişim kapısı icat etmez.

- Sınır, en iç `MODULE`/`NAMESPACE` bloğudur.
- Böyle bir blok yoksa kaynak dosyası tek modüldür.
- `#INCLUDE` metinsel birleşme olduğundan aynı modülde kalır.
- `IMPORT`/`USING` ile gelen ayrı kaynak modül sayılır; dış erişim reddedilir.
- Alan ve metot için aynı kural geçerlidir.

## KABUL S-587 C — denetimli nesne dönüştürme

Kabul, fakat kanonik ve belirsiz olmayan biçim `CAST(expr, Type)` olmalıdır; yerleşik çağrı kuralı gereği parantezlidir. `AS` dönüştürmesi yalnız dönüşüm bağlamında kabul edilir:

- `(nesne AS Sinif)` ifade içinde;
- `DIM hedef AS Sinif = (nesne AS Sinif)` ve `hedef = (nesne AS Sinif)` sağ tarafta;
- `DIM ... AS Tip`, `REDIM`, parametre ve `FOR` bildirimlerindeki `AS` tür bildirimidir, dönüşüm değildir.

Başarısız daraltma tüm ürün motorlarında ortak `UXB_CAST_FAILED` çalışma zamanı hatasıdır. `CAST` ve sınırlı `AS` aynı semantiğe sahip tek dönüşüm çekirdeğine iner; iki ayrı dönüşüm sistemi yapılmaz.

## KABUL S-557 A — iç içe sınıf adı

Kabul. İç sınıf kısa adıyla kendi dış sınıfında görünür; dışarıdan kanonik ad `Dis.Ic` olur:

- `DIM x AS Dis.Ic`, `x = NEW Dis.Ic()`;
- iç sembol kimliği çakışmasız biçimde `DIS__IC` benzeri üretilmiş ad olabilir, bu public sözdizimi değildir;
- iç sınıfa PUBLIC/PRIVATE/PROTECTED/RESTRICTED uygulanır;
- iç sınıf statik nested sınıftır, dış nesnenin örtük `THIS`/alan erişimi yoktur; gerekiyorsa açık dış nesne parametresi gerekir.

## S-791 akış işlemleri — kısmi karşı öneri

- `TAKE` lazy stream işlemi olarak kalır; kanonik biçim fluent `.TAKE(n)` (`Take(n)`), çünkü D30 örnekleri `.SNAPSHOT()`, `.ToList()` ve zincirli stream işlemlerini bu modelde tanımlar. `TAKE(s,n)` ikinci bir public yüzey olarak eklenmez.
- `BREAK` mevcut R2/D30 kontrol akışıdır; `EXIT DO` ile eşanlamlı yeni dönüşüm yapılmaz. Stream içindeki BREAK/RETURN/THROW/CANCEL tek cleanup yolundan `Close` eder.
- `CANCEL()` açık iptal isteğidir; `CLOSE()` ile aynı adlandırma/alias değildir. İptal sonrası kaynak kapanır, ikinci tüketim `UXB_STREAM_CONSUMED` verir; iptal durumu ve hata/temizlik semantiği kaybolmaz.
- Generator gövdesi backend'lerden önce ortak durum makinesine iner; JS/WASM ayrı `function*` dil yüzeyi öğrenmez. Değerli `RETURN` yasak, sonuçsuz `RETURN` generator'ı bitirir.

## G6 kalan kararları

- S-551 D1: L4 gereği literal öğe sayısı bildirilen boyuta **eşit** olmalı; eksik öğe sıfırlanmaz. Fazla/eksik için `UXB_LITERAL_COUNT_MISMATCH`, öğe tipi için `UXB_LITERAL_ELEMENT_TYPE`.
- S-849 D2: koleksiyon `PRINT` biçimi kararlaştırılana kadar açık `UXB_PRINT_COLLECTION` ret olarak kalır; biçim uydurulmaz.
- S-791 D3: yukarıdaki ortak durum makinesi; değerli RETURN ret.
- S-552 D4: DATAFRAME bu tasarım turunda uygulanmaz; kayıt KISMEN ve Mete tasarım kararına açık kalır.
- S-135 D5: dört ürün motorunda ölçülür; yalnız AST-x64 eski yolu S-803 kapsam dışı olarak ayrıca işaretlenir, sonucu düşürmek için kullanılmaz.
- D6 Mete kararı geçerlidir: sonu bilinmeyen STREAM/IIterator yalnız `DO EACH` ile gezilir; `FOR EACH` derleme zamanı `UXB_STREAM_FOR_EACH_UNBOUNDED` retidir.

Claude bu kararları SORUN_TAKIP'teki ilgili S kayıtlarına ve kendi uygulama/test notlarına taşıyabilir. Karar metni ortak; test kaynakları değiştirilmeden yeni kabul/ret testleri eklenmelidir.
