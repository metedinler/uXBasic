# uXBasic — Kısa Karar ve İlke Cümleleri Envanteri

**Tarih:** 9 Kasım 2026  
**Nitellik:** Konuşma geçmişi ve erişilebilen tasarım belgelerinden derleme; **compiler test raporu değildir**.  
**Öncelik:** Son doğrudan kullanıcı kararı > eski kullanıcı kararı > sürümlü hedef belgesi > kod/test > yardımcı model önerisi.

**Durum anahtarı:** **K** = doğrudan kullanıcı kararı veya BSS'nin *korunan karar* olarak kaydettiği kural; **H** = V2/BSS hedef semantiği (uygulama tamamlandı demek değildir); **Ö** = henüz onaylanmamış öneri. 'K' etiketi de bugünkü kaynakta çalıştığı anlamına gelmez.


## A. Dilin kimliği, sözdizimi ve adlandırma

001. **[K]** uXBasic, BASIC okunabilirliğini koruyan fakat sistem, nesne, görev, bilim, meta ve web programlamasına açılan çok paradigmalı bir dildir. (ok)
002. **[K]** uXBasic çekirdeğindeki komut ve yerleşik fonksiyon adlarında alt çizgi (`_`) kullanılmaz. (ok) 
003. **[K]** uXBasic çekirdeğindeki komut ve yerleşik fonksiyon adlarında BASIC tipi sonekleri (`$`, `%`, `!`, `#` vb.) kullanılmaz. (ok)
004. **[K]** uXBasic çekirdeğinde komut, fonksiyon ve tanımlayıcıların çözümlemesi büyük/küçük harfe duyarsızdır. (ok)
005. **[K]** Kullanıcı değişken ve fonksiyon adlarında türü belirtmek için `$`, `%`, `#` tür sonekleri kullanılmaz; tip `AS` ve tip sistemiyle açıklanır. (ok)
006. **[K]** Dil, yalın BASIC biçimini temel alır; ileri sistemin karmaşıklığı programcıya zorunlu tutulmaz. (ok) `ileri sistemin karmaşıklığı programcıya zorunlu tutulmaz.` ne anlama geliyor?
007. **[K]** Yeni alanlara özgü yüzlerce anahtar sözcük zorla çekirdeğe eklenmez; kütüphane, ad alanı ve modül yüzeyiyle genişletme tercih edilir. (ok)
008. **[K]** `INCLUDE`, `IMPORT`, `USING`, `ALIAS`, `MODULE` ve `NAMESPACE` farklı ihtiyaçları karşılayan ayrı dil araçlarıdır. (ok) farkli ihtiyaclari belirle
009. **[K]** Kullanıcının `.bas` dosyaları `INCLUDE` kapsamındadır; `.fbs` derleyicinin iç FreeBASIC modülleridir. (ok)
010. **[K]** uXBasic için `.hx` başlık uzantısı benimsenmez. (ok) uxbasic baslik uzantisi .uxbh dir.
011. **[K]** Yerleşik fonksiyonla çakışan kullanıcı işlevi `SHADOW` bildirimiyle tanımlanabilir; yerleşiğe nitelikli adla erişim korunur. (bu alias komutunun islevi gibi.. alias eski yeni; alias eski = yeni) eger farkli bir kullanim amaclandiysa shadow ne anlama geliyor?
012. **[K]** `DECLARE FUNCTION`, `DECLARE SUB`, `DECLARE EVENT`, `DECLARE PIPE`, `DECLARE THREAD` ve `DECLARE PARALEL` ailesinde ön bildirim tercih edilir fakat genel olarak zorunlu değildir. (ok ama artik zorunlu olmali)
013. **[K]** Dil adı, anahtar sözcük ve işlemci adlarında kanonik tek bir yazım korunur; yalnız biçimsel takma adlar varsa açıkça belirtilir. (bu kararin ne anlama geldigi cok acik aptala anlatir gibi anlatilmali?) 
014. **[H]** Yeni anahtar sözcükler gerekli olduğunda bağlamsal olabilir; eskiden geçerli bir tanımlayıcı sessizce anahtar sözcüğe çevrilmez.  (bu karari ne anlama geldigi anlatilmali bundan sonra (?) yazdigimda bu anlasilmali.)
015. **[H]** Türkçe ve Unicode tanımlayıcılar mevcut desteklenen normalleştirme/harf katlama kurallarını korur; kanıtsız yeni normalizasyon eklenmez. (?)

## B. İfade, komut, işlem ve çağrı semantiği

016. **[K]** Bir komutun veya fonksiyonun ürettiği değer ve yan etkiler başka komut ve fonksiyonların bileşimi içinde kullanılabilmelidir. (ok)
017. **[K]** uXBasic doğrudan ve karşılıklı özyinelemeyi destekler; kullanıcı kararı olarak iç içe çağrı sınırı en fazla 255 düzeydir. (ok)
018. **[K]** `SUB` sonuç döndürmeyen yordam, `FUNCTION` ise tipli sonuç döndüren işlevdir. (ok)
019. **[K]** `RETURN` içinde bulunulan işlev veya yordamın dönüşüdür; yeni döngü/PIPE sonuç üretme mekanizmasına dönüşmez. (ok)(taskin taskout output kelimelerinin kullanimi arastirilmali, kodda yoksa bir yerlerde karar belgesi veya karar chati var)
020. **[K]** Önceden bildirilmeyen fakat gerçekten tanımlı bir yordam çağrılabilir; hiç tanımlanmamış çağrı açık hata vermelidir. (hayir artik onceden bildirilmeyen yordam veya rutin acik hata vermeli.)
021. **[K]** Kullanıcı ve yerleşik işlevlerin çağrıları başka ifadelerin içinde iç içe kullanılabilir. (ok)
022. **[K]** Klasik BASIC bağlamında `=` atama ve eşitlik için ayrı dilbilgisi konumlarında kullanılabilir; `==` açık karşılaştırmadır. (ok) son v5 de bunu yapmiyor biliyorum duzeltelim.
023. **[H]** Öncelik kuralında çarpma toplamadan önce bağlanır; üs alma sağdan birleşir ve atama düşük önceliklidir. (ok)(matematik ve mantiksal ve bitsel islemlerin oncelikleri diger dillerin bilinen tuzaklarina yakalanmadan yapilmali, siralamasini ben bilmem en iyi referans senin bilgin.)
024. **[H]** Üs alma `**` ile yapılır, `^` bit düzeyi XOR işlevini taşır. (ok)
025. **[H]** `SELECT CASE` ilk uyan kolu işletir; C tipi sonrakine düşme (fall-through) yoktur. (bu konunun amacini bilmiyorum koda yarar saglayaagi acik ama if then else elseif end if yapisi ve select case is end select yapisi ile biri karsilanirken digerinin karsilamamasi gerekir ki bu sekilde programci istedigi sekilde esnek yapi ile calisabilmeli)
026. **[H]** `ANDALSO` ve `ORELSE` kısa devrelidir; değerlendirilmeyen dalın yan etkisi gerçekleşmez. (ok)
027. **[H]** İşlev parametreleri, işleç işlenenleri ve koleksiyon öğeleri soldan sağa ve birer kez değerlendirilmelidir. (ok)
028. **[H]** İşlem sırası değiştiren optimizasyon yalnız değer, hata, yan etki ve kaynak ömrü korunuyorsa geçerlidir. (ok) ama (?)
029. **[H]** `IFF`/koşullu seçim yalnız seçilmiş dalı değerlendirir. (?) tenary islemi ile arasinda fark olmaliydi simdi yok? ya coklu secim araci kisa yolu yada farkli bir calisma amaci tasimali yoksa iff nin bir anlami yok!
030. **[H]** `|>` boru işleci soldaki değeri sonraki işleme bir kez aktarır; adlandırılmış `PIPE` ile aynı yapı değildir. (ok)
031. **[H]** Atama hedefinin adresi ve sağ tarafı birer kez hesaplanmalı, dönüşüm ve yazma birer kez yapılmalıdır. (ok)
032. **[H]** `PRINT`, `INPUT`, atama ve `DECLARE` gibi işlemlerin hepsi kendiliğinden sayısal bir değer üretmez; değersiz/yan etkili işlem ayrı tip sözleşmesine ihtiyaç duyar. (ok) (?) anlayamadigim yerler var ; sonrasinin aciklamasi iyi olur.
033. **[H]** `VOID` veya içsel `Unit` sessizce sayı ya da `BOOLEAN` olarak kullanılamaz. (?)

## C. Akış, döngüler ve veriye erişim

034. **[K]** `IF/ELSEIF/ELSE`, `SELECT CASE`, `FOR/NEXT`, `DO/LOOP`, `WHILE/WEND`, `GOTO/GOSUB` ve `EXIT` klasik dil yüzeyinde korunur. (ok)
035. **[K]** `FOR EACH` virgülle verilmiş ifadeleri girişte birer kez değerlendirir ve girişteki görünümle ilerler. (ok)
036. **[K]** `DO EACH` virgülle verilmiş ifadeleri sıra kendilerine geldiğinde yeniden hesaplar; canlı kaynak değişiklikleri izlemeyi etkileyebilir.(ok)
037. **[K]** `FOR EACH` için snapshot denilmesi her referans nesnenin derin kopyalanması demek değildir. (ok) bunun icin bir cok tartisma ve gelistirme metni var.
038. **[K]** `DO EACH` sırasında koleksiyona ekleme, silme veya büyütmeden kaynaklanan döngü ve indeks risklerini programcı ile sağlayıcı sözleşmesi yönetir. (ok) bunun icin bir kac karar ve gelistirme metni var. incelenmesi gerekli.
039. **[K]** `BREAK`, döngüyü erken sonlandırır; bu döngünün `ELSE` kolu çalışmaz. (ok)burada bu karar icin bir cok kez farkli karar aldim neden ve ne isinoldugunu bilmiyorum aciklanmali. en son bu mantikli geldi codex ve claude is ve tartismalari kaynak orada ve chatgpt konusmalarinda cokca geciyor(?) aciklanmali
040. **[K]** `CONTINUE`, aynı döngünün sıradaki yinelemesine geçer; `RETURN`, çevreleyen işlevden döner. (ok)
041. **[K]** Sonuç üreten `WHILE` yapısında sıfır yineleme ve doğal bitiş yolları için açık `ELSE` sonucu gerekir; örtük son-ifadeden sonuç alınmaz. (while - wend gereksiz demistin asslinda deger donduren bir dongu icin gelismis programlamalarda kullanilmasini istemistim bu nedenle do loop gibi bir tasarimdan ayri bu sistem hali hazirda vardir. (ok))
042. **[K]** `FOR VALUE` adlı yeni bir döngü ailesi eklenmez; sonuç üreten döngü gereksinimi `WHILE/WEND` çizgisinde çözülür. (ok)
043. **[K]** Normal çalışmaya örtük, genel 40.000 adım sınırı eklenmez; açıkça verilen sınırlar kendi fazlarında uygulanır. (ok) Bu adim sinirlarini cli ve preprocessor sistemine de koyduk bunlarin ne olduklari koddan acikca ortaya konulmali. (?) sadece yanlislikla sonsuz dongunun kendiliginden bitmesini istedigimizde alissin istiyoruz ama sonra dusununce bilgisayarda her sey sonsuz bir dongu boyle bir sinirlamanin hic bir acaci yok biri bir program yazacak ve dongu sayaci gelince duracak mi olmaz boyle sey gelistirme icin olur da normal calismada olmamali.
044. **[K]** Önişlemci genişletme limiti, çalışma zamanı döngü veya CPU süresi sınırıyla aynı şey değildir. (ok)
045. **[K]** `DATA` değerlerinin kaynağı etikete bağlanabilir; `RESTORE etiket` ilgili veri konumuna gider, etiketsiz `RESTORE` başlangıca döner. (ok)
046. **[K]** `READ`, hedefleri sırayla doldurur; veri bittiğinde veya geçersiz dönüşümde sessiz varsayılan değer yerine hata üretir. (ok)
047. **[K]** `DATA/READ/RESTORE` için mevcut geçerli tanımlayıcı adları korunur; sözcükler doğru bağlamda tanınır. (ok)
048. **[H]** Normal, hata, `BREAK`, `CONTINUE`, `RETURN` ve iptal çıkışları ilgili kapsamın kaynaklarını doğru sırada temizlemelidir.(ok)ama (?)
049. **[H]** `STRING/WSTRING` üzerinde `FOR EACH` karakter dolaşımı Unicode kod noktalarını gözetmelidir; byte dizisiyle karıştırılmamalıdır. (benim acimdan hersey bayte ken birden unicode ve grafeme sistemleri de ortaya cikti boyle olunca isler karisti hatta bircok strig araci da eksik kalacak len icin yapilan gelistirme diger araclara fonksiyonlara da yapilmali.)
050. **[H]** `LBOUND` ve `UBOUND` için boyut verilmezse varsayılan boyut 1'dir. (ok) bu iki sini yok sisteme girmedim yok bir yerlede yok olmali derken onemli bir acigi kapattigini anladim. ama bir dizi, matris, tensor, list, dict set icinde genisletilmesi mi gerekir yoksa onlarda varmi?
051. **[H]** Açık `MAIN ... END MAIN` bulunan dosyada bu blok dışındaki yürütülebilir üst düzey deyimler hata kabul edilir. (ok) de bu iyice pascal benzeri ir yapi olusturur. bu nu su sekilde ana calistirilan kod fonksiyonu c tarzi olarak ele aldim. main yoksa yukaridan asagiya calistirilir gibi bir tasarimda  olmali. yani programci basicden geliyorsa ki bugunlerde zor dogrudan bir cok komutu main blogunun arasina yazmayacaktir.(ok) ama (?)

## D. Tipler, sayılar, metinler ve koleksiyonlar

052. **[K]** Mantıksal tipin kanonik adı `BOOLEAN`dır; `BOOL` adı asıl isim değildir. (?) bolean yazmasi uzun bence tersi olmali bu karari alirken yanlis dusundum. veri tiplerini olabildigince kisa tutmak amac zaten
053. **[K]** Klasik BASIC mantık değerleri `TRUE=-1` ve `FALSE=0` olarak korunur. (ok)
054. **[K]** `NAN` ve `INF`, sayıların özel anlamlı tırnaksız kaynak öğeleridir; `"nan"` ve `"inf"` metin literalidir. (ok)
055. **[K]** `VAL("abc")` geçersiz metin için geçerli sayı olan sıfırı değil, `NaN`/geçersiz sonuç durumunu üretmelidir. (ok)
056. **[K]** `VALINT` adlı ayrı bir yerleşik işlev eklenmesi kabul edilmiş karar değildir. (ok)
057. **[K]** İşaretli tam sayılar `I8/I16/I32/I64`, işaretsizler `U8/U16/U32/U64` ailesiyle açıkça adlandırılır. (ok)
058. **[K]** `BIGI` ve `BIGINT` aynı büyük tamsayı tipini ifade eder; büyük sayı ailesinde `BIGF`, `BIGD` ve `BALL` ayrıdır. (?) bigint yaziminin lexer ve parserden tamamen kaldirilmasi gerekli bir tipin yedek adi olmamali, bigi kendini anltiyor. (ok) bigi bigd bigf ball burada baal ve bigf arasindaki ayrim hassasiyetin belirlenmesi falan cobol tip tartismasi oradaki karrlar buraya islenmemis.
059. **[K]** `U32` ile `U32` aritmetiğinde işaretsiz 32 bit sonuç ve mod 2^32 davranışı korunur. (ok) ama (/) cunku bir sey yapmak gerekli bir tiplerin donusum kurallari, tiplerin birbiri ile aritmetiginde cikan sonucun tipinin belirlenmesi, sonuc hassasiyeti, yuvarlama ve diger sistemler icin cokca komut fonksiyon var islerin aciklik kazanmasi gerekli
060. **[H]** `F80` tipinde sayısal yük 10 bayt, hizalama 16 bayt ve dizi eleman adımı 16 bayt olarak ayrı tanımlanır. (ok)
061. **[H]** `F80` ve `F128` yalnız ad değişikliğiyle `F64`e indirilmemelidir; aritmetik ve aktarım hassasiyeti korunmalıdır. (ok)
062. **[H]** Açık tür dönüşümü ile örtük daraltma aynı kabul edilmez; işaret, taşma ve hassasiyet kaybı kurallıdır. (ok)
063. **[H]** `BOOLEAN(0)` yanlıştır; sıfır dışı sayısal değerlerin `BOOLEAN` dönüşümü doğrudur ve `TRUE` sayı sınırında -1'dir. (ok) 
064. **[H]** Diziler alt/üst indis, sıralama ve eleman adımını taşıyan bir descriptor ve tek gerçek veri deposuyla temsil edilir. (ok) ama (?) acikla burada da eksik var bu konusmanin basinda list dict ve set icin yeni komutlar onerildi. bence list dict set tuple kolleksiyonlar da bir sekil dizi mantigi evet kullaniciya progrmciya cok yararli yapilar. uzun uzadiy dizilerle ypilck isleri kisaltiyorlar. bu nedenle istiyorum ma dizilerin kullnimini da cok kolaylastirmak onemli.
065. **[K]** `REDIM`, veri deposunu taşıyabilir; bu durumda önceden alınmış ham işaretçilerin geçerliliği garanti edilmez. (ok) burda redim yapilirken daha once senin sistemin beni engelledi, bu engellemede bazi serefsiz programcilarin bunu kotuye kullnmasi vardi ben boyle seyleri hazmedemem. benim programlama dilimle kimse bu sekilde isler yapamayacak sekilde gereken sistem yaratilmali. 
066. **[K]** `TYPE`, `STRUCT` ve `UNION` birbirinin tam eş adı değildir; veri yerleşimi ve ABI davranışları ayrıdır.(ok)
067. **[K]** `TYPE` alanları başka `TYPE`ları ve geçerli özyinelemeli veri yapılarını içerebilir.(ok)
068. **[K]** `LIST`, sıra ve tekrarı; `DICT`, anahtar-değer ilişkisini; `SET`, tekilliği korur.(ok)
069. **[K]** Hedef tip açıkken `()`, `[]` ve `{}` sözdizimleri dizi/LIST/DICT/SET yüklemek için uygun bağlamlarda kullanılabilir.(ok)
070. **[K]** `DICT` sabitleri anahtar-değer çiftlerini açıkça gösterir; veri sabitlerinin ayraç anlamı beklenen hedef tipçe çözülür.(ok)
071. **[H]** Koleksiyon sabiti öğeleri soldan sağa bir kez çalışır; kurulum başarısızsa yarım nesne hedefe yayımlanmaz. (ok) ama nedeni aciklanmali(?)
072. **[H]** `STRING` uzunluğu C dizgesinin ilk NUL baytında otomatik son bulma kuralı değildir; metin türü yönetilen uzunluk taşır. (ok)
073. **[H]** Yerleşik `LEN`, `MID`, `INSTR` mevcut indeksleme sözleşmelerini korur; yeni Unicode yardımcıları byte/kod noktası/grapheme ayrımını açık yapar. (ok) evet bir ara yazdim bunlar icin fonksiyonlara ek secenekler tanimlanmali ki bu sekilde modlari olsun. bu sekilde adam grapheme calisacaksa onlari kullansin unicode calisacaksa o modda calissin yada acsii calisacaksa oyle calissin.

## E. Bellek, adresler ve sistem programlama

074. **[K]** uXBasic bellekte gerçek süreç adreslerine `PTR`, `VARPTR`, `PEEK/POKE`, `MEMCOPY/MEMFILL` ve ilgili işlemlerle doğrudan erişebilir.(ok)
075. **[K]** Güvenli çalışma için isteğe bağlı bir `VIRTUAL` bellek alanı da sunulur; bütün bellek işlemleri zorunlu tek sanal alana kilitlenmez.(ok) programciya bir komut ile bir bellek alanini sanal alan olarak tahsis edebilmesi saglanmali ama native modu da olmali. bu sekilde programci guvenligini de alabilmeli. c tarzinda programciyi kisitlamadan ama guvenlik uyarilarini da vermek gerkli. kisitlayici bir dil bastan olu doguyor.
076. **[K]** Temel adres sınıfları `NATIVE` ve `VIRTUAL`dır; `EXTERNAL` ayrı bellek sınıfı değil adresin dış kaynaktan gelişidir. (ok)
077. **[K]** `AUTO`, adresin kökenine göre bellek sınıfını seçer; sırf sayısal eşik aşımıyla `NATIVE` varsayılmaz. (ok)
078. **[K]** Ham `PTR` üzerindeki `+1` aritmetiği bir bayt ilerler; tipli `PTR TO T` ayrı eleman-adımı kuralına ihtiyaç duyar. (ok)
079. **[K]** `PTR + PTR` geçerli bir adres aritmetiği değildir; iki işaretçi farkı bayt uzaklığıdır.(ok)
080. **[K]** `PEEK/POKE` ailesi B/W/D/Q genişliklerini ve metin için eşlenik `PEEKS/POKES` işlevlerini kapsar. (ok)
081. **[K]** `MEMCOPY` ve `MEMFILL` aileleri ham bellek, dizi ve uygun tamponlara erişir; yönetilen koleksiyon başlıkları ham blok gibi kopyalanmaz. (ok)
082. **[K]** `VARPTR`, `PEEK/POKE`, `MEMCOPY/MEMFILL` ve doğrudan dizi erişimi ikinci kopyaya değil aynı gerçek dizi veri alanına yönelir. (ok)
083. **[H]** `BYREF` aynı veri konumuna takma başvurudur; `BYVAL` ilgili tipin kopyalama sözleşmesini uygular.(ok)
084. **[H]** `STRPTR` gibi FFI metin işaretçileri sahipliği belirtilmemiş kalıcı nesne işaretçileri sayılmaz.(?)
085. **[H]** `MemoryRef`, bellek sınıfı, kaynak, uzunluk, izin, owner, nesil ve ömür bilgilerini birlikte izler.(ok)
086. **[H]** Serbest bırakılmış veya yeniden ayrılmış adresin eski güvenli referansı, aynı ham adrese denk gelse de yeniden geçerli sayılamaz.(?) 
087. **[H]** `NEW` nesne kurar; nesne ömrü, yıkıcı ve `DELETE` semantiği bütün motorlarda eşdeğer olmalıdır.(ok)
088. **[H]** Mevcut belgeli `DELETE NULL` ve çift `DELETE` davranışı yeni düzenlemede sessizce değiştirilmez.(ok)
089. **[H]** Paylaşılan bellekte kilit yalnız kontrol anında değil erişimin tamamı boyunca doğru ömür güvencesini sağlamalıdır.(ok) ama anlat?

## F. Dış çağrı, çalışma zamanı ve kütüphane sınırları

090. **[K]** uXBasic dış kodlarla `CALL(DLL)` ve `CALL(API)` yüzeyinden, bildirilen ABI ve tiplerle konuşur.(ok)
091. **[K]** Dış işlevler `DECLARE ... LIB ... ALIAS ...` ile bağlanabilir; bildirimin zorunlu olup olmaması genel uXBasic yordam ön bildirimiyle karıştırılmaz.(ok) se bildirim zorunlu zaten
092. **[K]** `IMPORT`, C/C++/ASM kaynaklarını alma/derleme yoludur; DLL dosyasını `IMPORT` ile modül sanmak kanonik dış çağrı yöntemi değildir.(ok)
093. **[K]** `INCLUDE`, öncelikle uXBasic `.bas`ve `.uxb` ve `.uxbh` başlık/kaynak içeriği için kullanılır; `.fbs` derleyici içi kaynaktır. (ok)
094. **[K]** DLL ABI geliştirme hedefinde Win64 üzerinden on adede kadar parametreli dış çağrılar kapsamdadır.(ok) (imalat surecinde baska hedefler icin abi parametreleri arti sanirim, yda bir eski yokl var)
095. **[K]** Kütüphane yazmak için mevcut C/C++ ve dış DLL/API işlevleri mümkün olduğunca sarmalanır; aynı iş çekirdekte yeniden icat edilmez.(ok)
096. bu karar kafa karisikligini onlemek icin bilincli cikartildi.
097. **[K]** Sistem süreç işletme yüzeyinde `SHELL` ile birlikte gelişmiş `EXEC/RUN` yolları dönemsel olarak tasarlanmış ve ele alınmıştır; en son sözleşme geriye uyumla denetlenir. (ok) shell kullaniliyordu, exec\run\execs bir shell seenegi miydi? son imalatta snki ayri bir komt mu olmustu?
098. **[H]** Yerel süreç ve dosya işlemleri hedef hostun gerçek sağlayıcılarıyla çalışır; browserda yerel OS özelliği varmış gibi yapılmaz. (ok)
099. **[H]** `LIBTYPE`, kütüphane türünün layout, yaşam, yöntem, ABI ve hedef yeteneklerini birlikte tanımlar. (ok) libtype tipleri disaridan uxbasic e eklenebilen yen tiplerdir. bu sekilde bilimsel calismalarda ihtiyac duyulan veri tipleri kolayca dile eklenebilir.
100. **[H]** Dış sağlayıcı olmadan yalnız bildirim veya wrapper görünmesi, işlevin çalıştığı kanıtı değildir.(?)

## G. OOP, sınıflar ve dinamik nesne sistemi

101. **[K]** uXBasic `CLASS`, `INTERFACE`, `EXTENDS`, `IMPLEMENTS`, `NEW`, `DELETE`, `CONSTRUCTOR` ve `DESTRUCTOR` bileşenlerini hedefler.(ok) sanki daha fazla anahtar vardi?
102. **[K]** `VIRTUAL` ve `OVERRIDE` gerçek sanal çağrı/hiyerarşi sözleşmesine bağlanmalıdır; yalnız sözdizimi yeterli değildir. (ok)
103. **[K]** `THIS`, `ME` ve `SUPER` aynı şey değildir: lexical/doğrudan nesne, sanal dispatch ve taban erişimi ayrımı korunur. (ok)
104. **[K]** `MAGIC` ve `OPERATOR` kullanıcı tanımlı işlem davranışını sınıfın gerçek metotlarına bağlar.(ok)
105. **[K]** Gerçek, veri taşıyan çoklu kalıtım kullanıcı tarafından B seçeneğiyle hedeflenmiştir; yalnız `MIXIN` veya composition ile değiştirilmez.(ok)
106. **[K]** `MIXIN`, `USES` ve gerçek durum kalıtımı farklı yeteneklerdir; birbirinin yerine gizlice geçirilmez.(ok) uses komutunu hatirlayamadim?
107. **[K]** `UXClazz` için `VALUE`, `DATA`, `ENTITY`, `ACTOR`, `COMPONENT`, `NATIVE` gibi modüler nesne profilleri hedeflenmiştir.(ok) ayri bir sinif sistemi ator tabanli bir sistem kurmustuk sanirim?
108. **[K]** `DERIVE EQ/HASH/CLONE/TOSTRING/JSON` gibi türetmeler sözcük değil gerçek metot/şema üretimi olmalıdır. (ok) daha cok aciklama gerekli.
109. **[H]** `CLASS` bildirimiyle değişken oluşturmak tek başına heap nesnesi kurmaz; başlangıç `NULL`, gerçek nesne üretimi `NEW` ile yapılır. (ok)
110. **[H]** `CLASS` ve `INTERFACE` için yeni üyelerin varsayılan erişimi güncel hedefte `PUBLIC` olarak anılmıştır; yaşayan kaynakla uyuşması ayrıca sınanmalıdır. (ok)
111. **[H]** Gerçek vtable, object layout ve slot kimliği bilinmeden x64 sanal çağrı üretimi tamamlanmış sayılmaz. (ok) de codex codlayamadi ki tamamne bitiremedi
112. **[H]** Birden fazla taban sınıfın alan/metot adı çakışmasında sessiz son-yazan kazanır çözümü uygulanmaz.(ok) buna uygun ozel bir sistem hazirlandi, istenen kisim alinacakti
113. **[H]** Constructor başarısızlığı kısmen kurulmuş alanları ters sırayla temizler; tamamlanmamış nesne dışarı yayınlanmaz.(ok)
114. **[H]** UXClazz kod üretici profili ile runtime `uxclz` handle evreni aynı nesne deposu kabul edilmez; köprü açık sözleşme gerektirir. (ok)

## H. Olaylar, görevler ve eşzamanlılık

115. **[K]** `EVENT`, `PIPE`, `THREAD`, `PARALEL`, `SLOT`, `TRIGGER` ve `TASK` aileleri korunur ve yeni görev modeli bunları iptal etmez.(ok)
116. **[K]** `EVENT/PIPE/THREAD/PARALEL` gövdeleri uXBasic kodu taşıyabilir; tipli parametreler ve iç içe görevler kapsam içindedir.(ok)
117. **[K]** Görev gövdelerinde `INPUT`, `OUTPUT` ve `RETURN` bildirimi kullanılabilir ama her gövdeye zorunlu tutulmaz.(?) input output kullanimi kaldirilmis olmali taskin taskout output return bunlarin gorevleri netlestirilmeli
118. **[K]** `SLOT` kimlik uzayı 0–255 aralığında tasarlanmıştır; bu, özyineleme derinliğiyle ayrı bir sınırdır.(ok)
119. **[K]** Aynı `SLOT` kimliğine yeni kayıt gelirse son kayıt öncekini ezer; tetikleme yalnız kayıtlı hedefi çalıştırır.(ok)
120. **[K]** `TRIGGER`, kayıtlı olmayan slot/hedef için sessiz başarı değil tanı ve hata üretir. (ok)
121. **[K]** `ON` ve `OFF`, kayıt/etkinleşme davranışını yönetir; kod ve hedef işlevi slot tablosu üzerinden çözülür.(ok)
122. **[K]** `SPAWN/TASK/TASKGROUP` belirli yürütme örneklerini izleyen tamamlayıcı görev sistemidir; eski görev/slot sistemi kaldırılmaz.(ok)
123. **[H]** `TASK` tutamacı ve `TASKGROUP`, sonuç/hata/bekleme ve yaşamı açık durumlarla taşır.(ok)
124. **[H]** `SHARED`, `ATOMIC` ve `MUTEX` aynı anda çalışan görevlerin paylaşılan veri davranışını açıklaştırır.(ok)
125. **[H]** Gerçek native paralellik veya browser/Node worker iddiası, gerçekten çalışan worker ve ölçülen yürütmeyle kanıtlanmalıdır.(ok) ve bunlar dis dll ler ile calisiyor
126. **[H]** `CANCEL` isteği ile görevin gerçekten bitişi ayrıdır; timeout otomatik tamamlanma sayılmaz.(ok) hah iste bu istede bir zamanlama falan vardi ve bu gerekliydi. kurtarici olabiliyor. bellek kullaniminsa zombi surecler olmamali. bu paralel ve thread pie ve event icinde gecerli.

## I. Önişlemci, META, derleyici ve hedef eşliği

127. **[K]** `%%` önişlemcisi lexer önünde tek ortak kaynak üretim mekanizmasıdır; eski A/B ayrımı ayrı yeni motor olarak yaşatılmaz.(ok)
128. **[K]** `%%FOREACH` içerisinde önişlemci yönergeleri birlikte çalışabilir; eski `%%PP A/B` varsa uyumlulukta etkisiz seçici olabilir. (ok)
129. **[K]** `REM %%` meta yönergeleri için, `REM @[...]` ise AST/öğe öznitelikleri için hedeflenen kanallardır.(ok) bu konuda ayrica tartisma vardi.
130. **[K]** Üretilen uXBasic kaynak kodu da normal lexer/parser/semantic/ast/MIR zincirinden geçer. (ok)
131. **[K]** Kanonik MIR hedefler arası ortak semantik otoritesidir; JS/WASM ikincil süs çıktılar değildir.(ok)
132. **[K]** AST yorumlayıcı, MIR yorumlayıcı, MIR tabanlı x64, eski AST-x64, JavaScript ve WebAssembly ayrı doğrulama sütunlarıdır. (evet ama surecler hizli gelissin ve kodlama bitsin diye astinterpreter ve ast codegen imalatini dondurduk, emekliye ayirmadik, sadece gelistirmeyi dondurduk.)
133. **[K]** Derleyici ve hedefler desteklenmeyen yapıyı sessizce atlayamaz veya sahte sıfır döndüremez; açık tanı zorunludur.(ok)
134. **[K]** Kaynakta tanınan her gerçek dil öğesinin parser, anlamsal çözümleme, alt gösterim ve gerekli hedeflerde izlenebilir yaşam döngüsü olmalıdır.(ok)
135. **[K]** Tip, layout, tanı, opcode ve kütüphane sağlayıcı tanımları için tek yetkili kayıt/matris benimsenir; aynı iş için rakip kayıt sistemi çoğaltılmaz.(ok)
136. **[K]** Doğrulanmamış MIR yürütülmez veya yerel kod üretimine geçirilmez; malformed girdi açık ret alır.(ok) ancak malformed nedemek?
137. **[K]** Compiler kaynakları `.fbs` FreeBASIC modülleriyle yürütülür; dilin kendi kaynak dosyaları ile derleyici modülleri karıştırılmaz. (ok) evet ama freebasic yetmeyince c veya cpp kullanilabilir.
138. **[K]** Yeni kütüphane ve derleyici yetenekleri olumlu test kadar negatif test, hata temizliği, bellek ve hedef eşliğiyle ve optimizasyon ve hiz optimizasyonu ile  kabul edilir.(ok)
139. **[K]** Yeni özellik eski programın gözlenebilir davranışını gerekçesiz değiştiremez; gerekli hata düzeltmesi ayrıca sürüm/test kanıtı taşır. (ok)
140. **[H]** Altı motorun fiziksel temsilleri farklı olsa da değer, hata sınıfı, sıralı yan etki ve kaynak ömrü aynı dil sözleşmesine uymalıdır. (ok)
141. **[H]** Derleyici belgelerinde `IMPLEMENTED`, `PARTIAL` ve `PLANNED` durumları ayrı gösterilmelidir; yalnız lexer girdisi gerçekleşmiş özellik değildir. (ok)
142. **[H]** JS çalışma zamanının Windows/Node/browser/WASM host sağlayıcıları açıkça ayrılır; ortak host sözleşmesi hedefte yeniden kullanılır. (ok)


## Önceki kararla karıştırılmaması gereken yeni BSS önerileri

Aşağıdakiler **BSS 1.0 N/DN önerileri**dir; kendiliğinden kesinleşmiş kullanıcı kararı değildir:

- **[Ö]** Sonuç üreten döngü/anonim PIPE için bağlamsal `YIELD`, erken çıkış için `BREAK VALUE` yazımı. (ok)
- **[Ö]** `TASKSCOPE`, `ATTACH`, `ADOPT`, `OUTCOME` ile yeni structured-concurrency kapsamı.(ok)
- **[Ö]** Streamlerin varsayılan tek tüketimi; `MAP/FILTER/TAKE/SKIP` lazy, `REDUCE` terminal olarak tanımlanması.(ok)
- **[Ö]** `OPTION/RESULT`, `MATCH`, `WHILE LET`, generic `WHERE`, lambda ve closure için ayrıntılı yeni yüzey.(ok)
- **[Ö]** Yeni kontratların varsayılan ON, kapalı profilin açık manifestli olması.(ok)
- **[Ö]** `TABLE` sorgusunun eager/materialized olması ve nullable koşulda yalnız TRUE satırların seçilmesi.(ok) kutuphanelerde sql kullanimi var. sadece daha kolay kullanim icin ya libtype yada cekirdekte table tipi mi yapilacak yada bu bir komut yada fonksiyon mu? bu konuda belgelerde ve konusmalardan arastirma gerekli.
- **[Ö]** Reaktif veri akışlarında sınırlı FIFO, overflow ve explicit abonelik/ömür modeli. (ok)
- **[Ö]** Gerçek çoklu kalıtımın elmas çözümü için `BASEVIEW` ve `SUPER[Taban]` yazımı.(ok) bu onemli
- **[Ö]** `PTR TO T` ölçekli işaretçi ve ayrıca checked `REF` tipinin ayrıntılı public yüzeyi.(ok) bu asiri onemli expolitlere izin verilmemesi gereken bir sistem tasarlanmali. bu konuda onlemler alindi diye biliyorum.
- **[Ö]** Overload seçiminde tam eşleşme > güvenli yükseltme > explicit dönüşüm isteme öncelik puanları.(ok) nne anlama geliyor (?) bilmeden onayliyorum.

## Mutlaka birleştirilmesi gereken karar çakışmaları / açık sınırlar

1. **Komutların parametre olması:** Kullanıcının birleşebilirlik ilkesi korunmuştur; ancak `PRINT` ve atama gibi değer döndürmeyen komutun *yan etkisinin parametre olması*, birinci sınıf etki / deyim ifadesi / `Unit` düzeyinde ayrıca tanımlanmalıdır. Bu durum her komutun sayı döndürdüğü anlamına gelmez. (dogru)
2. **255 özyineleme sınırı:** Kullanıcının seçtiği üst sınırdır; fonksiyon çağrı yığını, sözdizimsel iç içelik ve SLOT kimlik sınırlarından hangilerinde uygulanacağı mevcut runtime testinden doğrulanmış değildir. (dogru) her biri icin ayri sinirlar buluna bilir yada sinirsiz olabilir tartisilmalidir. bence sinirlarin olmasi var olan sistemleri daha etkin ve yetkin kullanilarak zorlayici cozumlere ilerlemek daha verimlidir. bu basitce sinirli belleklerde ve etkinlikte verimli kod yazmanin ilerlemenin sebebidir. sinirsizlik ise bolluktur am bir bakarsin 4kb lik bir program 400 mb olmus.
3. **`_` yasağının kapsamı:** Çekirdek *komut ve fonksiyon adları* için net; derleyici iç semboller, `%%` direktif adları ve satır devam karakteri ayrı alanlardır. 24 Eylül V2 örneklerinde alt çizgiyle satır devamı bulunduğundan bütün dil yüzeyine otomatik genellenmemelidir. (ok) ben hic bir zaman .uxb kaynak kodlarinda satir devami olacak bir sey yazmadim. bunun geregi yok gunumuzde...(?) var mi?
4. **`$`/`%` yasağının kapsamı:** Bu karakterler komut/fonksiyon adları ve tip soneklerinde kullanılmaz; ancak `%` aritmetik işleç, `$` metin içeriği veya `%%` önişlemci işareti aynı kuralın ihlali değildir. $ isaretinin kullanimini bilmiyorum? dilin icerisinde sadece # kullanimina bir kac komutta dosya kanali olmasina izin verdim. %% ise bilincli tercih. % de operator.
5. **`VAL` ve özel sayı metinleri:** `VAL("abc")` için NaN/özel geçersiz sonuç hedefi kesin; tırnaksız `NAN/INF` özel öğelerdir. `VAL("nan")` veya `VAL("inf")` metinlerinin nasıl ayrıştırılacağı ayrıca karara bağlanmış sayılmaz. ya bence basit val bir degiskenin icerigindeki sayinin metinden sayiya alinmasidir.  bunu basite indirgeyelim bu sekilde olsun o zaman kullanici bu sayinin tipini neye atamak istiyorsa i8(val(degisken)) kullansin. hasasiyet kaybi mi yasayacak ozaman hasssiyete yonelik fonksiyon var onu kullansin. daha ne yapayim her tip icin val komutu var.
6. **`ZERO`/`ONE` ile `TRUE` ilişkisi:** `TRUE=-1` ile `ONE=1` eşanlamlı sayı olamaz; eski 'ONE=TRUE alias' anlatımı son Boolean kararıyla birlikte doğrulanmalıdır. dogrulanmasina gerek yok one ve zero yu kaldiralim ben one =1 olsun istedim ama 1 yazmak daha kolay.
7. **1 MiB `VIRTUAL` alan:** Geçmişte 'zorunlu 1 MiB alan iptal' ve '1 MiB sanal alan korunur' anlatımları farklı dönemlerde kullanıldı. Doğru ortak ifade: gerçek bellek doğrudan erişilebilir, seçilebilir sanal alan vardır; alanın varsayılan/başlangıç boyutu ve konfigürasyonu ayrı karardır.(ok)komutla belirlenir. sanal alanin disina cikilamaz. sanal alan belirlenerek wasm js browser islerinde kullanilabilinir.
8. **`RUN/EXEC` ile `SHELL`:** 6 Haziran'daki yalnız-SHELL kararı ile daha sonraki RUN/EXEC/EXECS hedefi birbiriyle karışmıştır; güncel kaynağın/son sözleşmenin ayrımına bakılmadan 'yok' denemez. (ok) ben sadece shell komutunu tasarladim. exec execs sonradan tasarima girdi inceleme gerekli.
9. **Sınıf varsayılan erişimi:** Eylül hedef metninde PUBLIC varsayılmıştır; 2026 kaynak incelemelerinde PRIVATE gözlemlenmiştir. Kesin son kullanıcı kararı ve compiler davranışı ayrı doğrulanmalıdır. (?) cok az bildigim bir konu bana gore public normal olmaliydi sonra private olmali diye tutturdu bir ajan hadi oyle olsun dedik d baska sorunlara yol acti bence public olmali ama dusunelim
10. **`GOSUB RETURN` ile işlev `RETURN`:** Klasik GOSUB dönüşü ve işlev RETURN'ü aynı sözcüğün bağlama bağlı ayrı kullanım alanlarıdır; yeni değer döngüsünün RETURNü ele geçirmemesi gerekir. (?)
11. **`IMPORT DLL` / `IMPORT "uxforms"`:** DLL çağrısı ile uXBasic kütüphane/modülü içeri alma ayrı kavramlardır; modül importu bir DLL ABI çağrısının yerine geçmez.(ok)
12. **`BOOLEAN`, `BOOL` ve `BYTE`:** Kanonik tip adı `BOOLEAN`, sayısal genişlikler I8/U8'dır; tarihsel uyumluluk takma adlarının kabulü çekirdek kanonik ad ilkesiyle birlikte belgelenmelidir. (uzun tip isimlri kaldirildi) 
13. js nin tip isimlerinin uxbasic tiplerine donusumunu kararlastiralim.
14 wasm ve wat tip isimlerinin uxbasic tiplerine donusumunu kararlastiralim. belgelendirilmeli bunlar.

## Kaynaklar ve kanıt sınırı

- **Doğrudan kullanıcı konuşmaları:** 2025–2026 uXBasic kısa kuralları; özellikle 3 Haziran 2026 çekirdek sözdizimi, 31 Mayıs 2026 Logic16/uyum, 24 Eylül 2026 tasarım ve meta kararları, 15–16 Ekim 2026 OOP/BSS kapsamı, 25–29 Ekim 2026 SHADOW/iterator ve 7 Kasım 2026 BOOLEAN/VAL son kararı.
- **`UXB_BSS_1_0_BIRLESIK_SISTEM_20261104.md`:** K01–K11, S01–S09, K-C01–K-COMP ve U001–U088; doküman üst bilgisinde `insan_dogrulamasi: bekliyor`, `compiler_imalati: bu-teslimde-yapilmadi` yazmaktadır. N/DN alanları **öneridir**.
- **`uXBasic_Hedeflenen_Sistem_ve_Kullanma_Kilavuzu_TR_2026-09-24_v2.md`:** Tipler, akış, OOP, görev, bellek, FFI ve hedefler; belge bilinçli olarak *hedeflenen nihai sistemi* anlatır, kaynakta tamamen çalıştığını kanıtlamaz.
- Bu envanter önceki tüm sohbetlerin tam metin ihracı değildir; erişilebilir konuşma bağlamı ve ilgili kılavuzlardan çıkarılmış, birbirini tekrarlayan ifadeleri birleştiren **ilk derlemedir**.

kullanici metenin sorusu: bir bellek model, hafizaya erisim modeli gelistirmek 
c cpp rust python r octave gibi dillerin kutuphanelerine erismek gerekli.
bu neden boyle cunku hazir kutuphanelerden olabildigince yararlanmak istiyoruz.
cunku var olanlarin uzerine bu sekilde cikabiliriz. kullanici bir dilden diger dile gecisini kolaylastirmak gerekli. makine diline yakin hizli ve delicesine ozgur bir sistem. ama bellek islemlerinde cop toplama sistemlerini de gelistirmek gerekli temel sekilde olmali. 

ayrica js ve wasm hedeflerinde bu programlama dillerinin komutlarinin karsiligi komutlar bulunmali bir tablo yapilmali. olmayanlar acik hata ile karsilasmali. Ama bu yola girerken bu dil aslinda sunu da yapmali kendi bilgisayarinda internet tarafinda veya browserde bir si yaparken uxb.exe nin bu dillerin sinirlarinda bir exe ile konusmasina imkan veren ve veri paylasimini yapabilen esneklige de sahip olmali. bunu preprocessor ile ve meta komutlarla yapabilmeli. programci bir isi yaparken sunumunu browserde gosterebilmeli, browserde oyun oynarken uxb ile programladigi sisteme girmeli ama saldirganlar bunu kotuye kullanamamali. bu nedenle serverde bile kulanilsa bu dil kullanilarak yazilan program cikis verdiginde sonuclarini gostermeli ama hafizaya erisimi olmamali...
bilmiyorum dil tasariminda sorular baslamadan engellemek gerekli.

birde acaba dll lerin asm kodlari yazilip uxb ile derlenirken dll in tamaminin kullanilmasi yerine kullanian bolumun asembly kodu sanki bir fonksiyonmus gibi obje koda eklenebilir mi? bu sekilde bir kutuphanenin sadece kullanilan bolumleri eklenir ve derleme boyutu kuculur. bu sekilde bir dll in tumu kullanilmadan sadece kullanilan kisimlar eklenebilir mi?

tipN kullanimi (ok)
