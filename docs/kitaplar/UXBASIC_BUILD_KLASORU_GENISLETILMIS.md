# uXBasic Build Klasörü — Genişletilmiş İkinci Kitap

**Yapısı, belgeleri, günlükleri, hata kodları, araçları ve hata çözümleme yöntemi**

---

## İçindekiler

**Birinci Kısım — Genel Düzen**
1. [Giriş ve kapsam](#1-giriş-ve-kapsam)
2. [Üst düzey düzen](#2-üst-düzey-düzen)
3. [Sabit alanlar](#3-sabit-alanlar)
4. [Çalışma yuvaları ve koşu kimliği](#4-çalışma-yuvaları-ve-koşu-kimliği)

**İkinci Kısım — Program Derleme Çıktıları**

5. [Derleme hattı](#5-derleme-hattı)
6. [Yuvanın iç yapısı](#6-yuvanın-iç-yapısı)
7. [Yerel program paketi](#7-yerel-program-paketi)
8. [Web çıktıları](#8-web-çıktıları)

**Üçüncü Kısım — Belge ve Günlük Biçimleri**

9. [JSON belgelerinin ortak biçimi](#9-json-belgelerinin-ortak-biçimi)
10. [JSON belgeleri kataloğu](#10-json-belgeleri-kataloğu)
11. [Günlük dosyaları](#11-günlük-dosyaları)

**Dördüncü Kısım — Hata Çözümleme**

12. [Hata kodları](#12-hata-kodları)
13. [Çıkış kodları](#13-çıkış-kodları)
14. [Bir hatanın kayıtlardaki görünümü](#14-bir-hatanın-kayıtlardaki-görünümü)
15. [Hata türüne göre başvuru sırası](#15-hata-türüne-göre-başvuru-sırası)

**Beşinci Kısım — Test Kanıtları ve Yönetim**

16. [Test kanıt klasörleri](#16-test-kanıt-klasörleri)
17. [İki derleyici sürümünün karşılaştırılması](#17-iki-derleyici-sürümünün-karşılaştırılması)
18. [Saklama, taşıma ve gizlilik](#18-saklama-taşıma-ve-gizlilik)

**Altıncı Kısım — Araçlar ve Betikler**

19. [Araçların sınıflandırılması](#19-araçların-sınıflandırılması)
20. [Derleyiciyi derleyen araçlar](#20-derleyiciyi-derleyen-araçlar)
21. [uXBasic programı derleyen araçlar](#21-uxbasic-programı-derleyen-araçlar)
22. [DLL derleyen araçlar](#22-dll-derleyen-araçlar)
23. [Test ve karşılaştırma araçları](#23-test-ve-karşılaştırma-araçları)
24. [Hata okuyucu: uxb_hata_oku.py](#24-hata-okuyucu-uxb_hata_okupy)

**Ekler**

- [Ek A. Dosya dizini](#ek-a-dosya-dizini)
- [Ek B. Terimler sözlüğü](#ek-b-terimler-sözlüğü)
- [Ek C. Genel hata sınıfları](#ek-c-genel-hata-sınıfları)
- [Ek D. Yapısal hata kodlarının tam listesi](#ek-d-yapısal-hata-kodlarının-tam-listesi)
- [Ek E. Katalog dışında kalan tanı kodları](#ek-e-katalog-dışında-kalan-tanı-kodları)
- [Ek F. Hata okuyucunun kaynak metni](#ek-f-hata-okuyucunun-kaynak-metni)

---

# Birinci Kısım — Genel Düzen

## 1. Giriş ve kapsam

uXBasic derleyicisi bir kaynak programı çalıştırırken ya da derlerken çok sayıda dosya üretir: ara gösterimler, assembly metni, nesne dosyası, yürütülebilir program, web paketi, tanı belgeleri ve günlükler. Bu dosyaların toplandığı yer, proje kökündeki `build` klasörüdür.

`build` bir **üretim alanıdır**. İçindekiler kaynak koddan ya da araçlardan türetilir; bu nedenle klasör sürüm denetiminin dışında tutulur (`.gitignore` içinde `/build/`). Dilin kaynak kodu `src`, testlerin kaynağı `tests`, belgeler `docs` altındadır.

Klasörü anlamak için içindeki her dosyayı ezberlemek gerekmez. Üç soru çoğu kez yeterlidir: Bu dosyayı hangi araç üretti? Hangi işin sonucunu taşıyor? Son çalışmaya mı, daha önceki birine mi ait? Kitap boyunca her klasör ve belge bu üç soruya göre açıklanır.

### 1.1 Klasörün cevapladığı sorular

| Soru | Başvurulacak bölüm |
|---|---|
| Bu klasörü kim, ne zaman oluşturdu? | 2, 3 |
| Son derlemenin çıktısı nerede? | 4 |
| Üretilen program hangi dosyalarla birlikte çalışır? | 7, 8 |
| Bir JSON dosyasındaki alan ne anlama gelir? | 9, 10 |
| Program derlenmedi; neden? | 14, 15 |
| Bir test neden başarısız sayıldı? | 16 |
| Yeni derleyici eskisinden iyi mi? | 17 |

### İki ayrı derleme işi

“Derleme” sözcüğü bu klasörde iki farklı iş için kullanılır. İkisi karıştırıldığında yanlış günlüğe bakılır ve hata yanlış yerde aranır.

**Birinci iş, derleyicinin kendisinin üretilmesidir.** uXBasic derleyicisi FreeBASIC diliyle yazılmış bir programdır. Kaynak dosyaları `.bas` ve `.fbs` uzantılıdır, `src` klasöründe bulunur ve FreeBASIC derleyicisi `fbc64.exe` ile derlenir. Sonuç `uxb.exe` dosyasıdır. Bu işi yalnız derleyiciyi geliştirenler yapar.

**İkinci iş, bir uXBasic programının derlenmesidir.** Kullanıcının yazdığı `.uxb` ya da `.bas` uzantılı program, hazır `uxb.exe` ile derlenir. Sonuç kullanıcının programıdır: `program.exe`, JavaScript ya da WebAssembly dosyası.

```mermaid
flowchart TB
    subgraph A["Birinci iş: derleyicinin üretilmesi"]
        A1["src klasörü<br/>.bas ve .fbs<br/>FreeBASIC dili"] -->|"fbc64.exe"| A2["uxb.exe"]
    end
    subgraph B["İkinci iş: kullanıcı programının derlenmesi"]
        B1["oyun.uxb ya da oyun.bas<br/>uXBasic dili"] -->|"uxb.exe"| B2["program.exe<br/>output.js<br/>output.wat"]
    end
    A2 -.->|"ikinci işin aracıdır"| B
```

| Özellik | Derleyicinin derlenmesi | uXBasic programının derlenmesi |
|---|---|---|
| Kaynak dil | FreeBASIC | uXBasic |
| Kaynak yeri | `src/` | Herhangi bir klasör |
| Kaynak uzantısı | `.bas`, `.fbs` | `.uxb`, `.bas` |
| Kullanılan araç | `fbc64.exe` | `uxb.exe` |
| Başlatan komut | `build_64.ps1` | `uxb bld`, `uxb run`, `uxb jsw`, `uxb wat` |
| Ürün | `uxb.exe` | `program.exe`, `.js`, `.wat`, `.wasm` |
| Çıktı yeri | `bin/` ve `build/compiler/` | `build/son/` |
| Günlük | `compiler_x64_fbc.log`, `derleme.log` | `<kaynak_adı>.hata.log`, `layer_events.log` |
| Hata biçimi | `dosya(satır) error N: …` | `UXB_…`, `PARSER_…`, `E.xxxx` |

`.bas` uzantısı iki işte de görülür. Uzantı dili belirlemez; belirleyici olan dosyayı hangi derleyicinin okuduğudur. `src/main.bas` bir FreeBASIC dosyasıdır ve `uxb.exe` ile derlenmez. Kullanıcının `oyun.bas` dosyası ise uXBasic programıdır ve `fbc64.exe` ile derlenmez.

Bu ayrım hata ararken ilk adımdır:

```text
YORDAM HangiDerleme(ileti)
    EĞER ileti "<dosya>.fbs(<satır>) error <n>:" biçimindeyse
        DÖNDÜR "derleyicinin kendisi derlenirken hata oluştu"
    EĞER ileti UXB_, PARSER_, LEX_, PREPROCESSOR_ ya da CLI_ kodu taşıyorsa
        DÖNDÜR "bir uXBasic programı işlenirken hata oluştu"
SON
```

### 1.2 Gösterim kuralları

| Gösterim | Anlamı |
|---|---|
| `<yuva>` | Bir derlemenin yazdığı klasör; örneğin `build/son` (Bölüm 4) |
| `<koşu_kimliği>` | Derleyicinin her çalışmaya verdiği benzersiz ad |
| `<kaynak_adı>` | Kaynak dosyanın uzantısız adı |
| `<motor>` | Programı çalıştıran ya da derleyen yol (AST, MIR, x64, JS, WASM) |
| `<build_kimliği>` | Belirli bir derleyici sürümünün deneme adı |

Kod bloklarındaki yordamlar yalancı koddur; doğrudan çalıştırılmak için değil, izlenecek mantığı göstermek için yazılmıştır.

---

## 2. Üst düzey düzen

`build` altındaki öğeler dört sınıfa ayrılır.

Klasör açıldığında çok sayıda ad görülür, ancak bunların büyük bölümü aynı türden çıktının yinelenmesidir. Adlara tek tek bakmak yerine önce hangi sınıfa ait oldukları belirlenir.

```text
build/
│
├── compiler/              ┐
├── runtime/               │
├── json/                  │  SABİT ALANLAR
├── manual/                │  Adı ve görevi değişmez
├── web/                   │
├── scratch/               ┘
│
├── son/                   ┐
├── son_2/ … son_<n>/      │  ÇALIŞMA YUVALARI
├── <koşu_kimliği>/        ┘  Program derleme çıktıları
│
├── <build_kimliği>/          ADLANDIRILMIŞ ALANLAR
│                             Deneme, test kanıtı, arşiv
│
├── calisma_gunlugu.tsv    ┐  KÖK KAYITLARI
└── son.kilit …            ┘  Koşu defteri ve yuva kilitleri
```

Sabit alanlar bir binanın bölümleri gibidir: yerleri ve görevleri değişmez. Çalışma yuvaları ise ortak kullanılan çalışma masalarına benzer; gelen boş masaya oturur, işini yapar, sonraki kullanıcı aynı masayı yeniden kullanır. Adlandırılmış alanlar, belirli bir iş için ayrılmış ve adı konmuş klasörlerdir.

### 2.1 Sınıfların karşılaştırılması

| Sınıf | Üreten | Üretim zamanı | Ömrü |
|---|---|---|---|
| Sabit alan | Derleme betikleri, denetim araçları, derleyicinin varsayılan yolları | İlgili araç çalıştığında | Kalıcı; içerik yenilenir |
| Çalışma yuvası | Derleyici | Her program derlemesinde ya da çalıştırmasında | Geçici; sonraki koşu üzerine yazar |
| Adlandırılmış alan | Geliştirici ya da test koşucusu | Klasör adı açıkça verildiğinde | Sahibinin kararına bağlı |
| Kök kaydı | Derleyici | Her koşuda | Birikir |

Çalışma yuvası dışında kalan ve adı bu belgede geçmeyen bir klasör, büyük olasılıkla `--run-id`, `--out-root` ya da bir test koşucusunun çıktı seçeneğiyle açılmış adlandırılmış bir alandır. Türü adından değil, içindeki dosyalardan anlaşılır:

```text
YORDAM KlasörTürünüBelirle(klasör)
    EĞER klasör/json/run_manifest.json VARSA
        DÖNDÜR "program derleme çıktısı"
    EĞER klasör/build_result.json VARSA
        DÖNDÜR "çalışma zamanı derlemesi"
    EĞER klasör altında summary.json VE run_identity.json VARSA
        DÖNDÜR "test kanıtı"
    EĞER klasör yalnız .exe ve .dll İÇERİYORSA
        DÖNDÜR "ikili arşivi"
    DÖNDÜR "sınıflandırılmamış; içeriği incelenmeli"
SON
```

---

## 3. Sabit alanlar

### 3.1 Özet

| Klasör | İçerik | Üreten | Ne zaman |
|---|---|---|---|
| `compiler` | Derleyicinin kendi derleme çıktıları | `compiler/scripts/build_uxb_main_64.ps1` | Derleyici yeniden derlendiğinde |
| `runtime` | Çalışma zamanı DLL'i ve bağımlıları | `native/uxb_runtime/build_runtime_dll.ps1` | Çalışma zamanı yeniden derlendiğinde |
| `json` | Depo bütünlük denetimi raporları | `tool_py/tools/Stools/run_validate_all_gate.ps1` | Denetim elle başlatıldığında |
| `manual` | Hedefi belirlenmemiş erken günlükler | Derleyicinin hata merkezi | Çıktı yuvası açılmadan hata oluştuğunda |
| `web` | Varsayılan web çıktısı | Web arka ucu | Açık hedef verilmediğinde |
| `scratch` | Geçici deneme çıktıları | Geliştirici | Elle hedef gösterildiğinde |

```mermaid
flowchart LR
    A["Derleyici derleme betiği"] --> C["compiler/"]
    B["Çalışma zamanı derleme betiği"] --> R["runtime/"]
    D["Bütünlük denetimi"] --> J["json/"]
    E["uXBasic derleyicisi"] --> S["son/ ve diğer yuvalar"]
    E -->|"erken hata"| M["manual/logs/"]
    E -->|"hedefsiz web çıktısı"| W["web/"]
    R -->|"DLL kopyalanır"| S
```

### 3.2 `compiler` — derleyicinin üretimi

Bu klasör uXBasic programlarının değil, **uXBasic derleyicisinin kendisinin** derlenmesine aittir. Derleyici FreeBASIC ile yazıldığından üretimi ayrı bir betikle yapılır.

Sıradan bir kullanıcının bu klasöre bakması gerekmez. Program derlenirken hata oluştuğunda da başvurulacak yer burası değil, çalışma yuvasıdır.

| Dosya | Görevi |
|---|---|
| `compiler_hosts.json` | Üretilen derleyicilerin künyesi (`uxb.compiler_hosts.v1`) |
| `uxb_runtime.dll` | Derleyicinin kullandığı çalışma zamanı |
| `libuxb_runtime.dll.a` | Bağlayıcının DLL'i tanıması için gereken içe aktarma kitaplığı |

`compiler_hosts.json` içinde `x64`, `x64_alias`, `x86`, `target_codegen` ve `generated_at` alanları bulunur. Kaynaklar son derlemeden yeni değilse betik derleme yapmaz ve `COMPILER_UP_TO_DATE` iletisini verir.

Derleyici özel bir çıktı yoluna üretilirse yanına `compiler_interpreter_runtime.json` yazılır. Bu belge, yorumlayıcının gereksindiği dosyaları ad, boyut ve SHA-256 özetiyle listeler.

### 3.3 `runtime` — çalışma zamanı kitaplığı

Çalışma zamanı, derlenmiş programların çalışırken başvurduğu ortak hizmetleri (metin, dosya, görev, bellek ve benzeri) sağlayan DLL'dir. Kullanıcı programındaki birçok işlem, yürütülebilir dosyanın içine tekrar tekrar yazılmak yerine bu ortak dosyadan çağrılır.

Derleme betiği iki biçimde kullanılır:

| Kullanım | Çıktının yeri | Diğer klasörlere etkisi |
|---|---|---|
| Varsayılan | `native/uxb_runtime/build/` | Yeni DLL `bin`, `build/compiler` ve `dist` altına da kopyalanır |
| `-OutputDirectory build/runtime/<ad> -SkipPublish` | `build/runtime/<ad>/` | Hiçbir ortak klasör değişmez |

`build/runtime` altındaki klasörler ikinci biçimin ürünüdür. Böylece yeni bir çalışma zamanı, kullanılmakta olan sürüme dokunmadan denenebilir:

```text
runtime/
└── <derleme_adı>/
    ├── build_result.json            derleme künyesi
    ├── uxb_runtime_auto_gxx.log     derleyici ayarları ve iletileri
    ├── uxb_runtime.dll              çalışma zamanı
    ├── libuxb_runtime.dll.a         içe aktarma kitaplığı
    └── *.dll                        bağımlı kitaplıklar
```

`build_result.json` (`uxb.runtime_build.v2`) alanları:

| Alan | Anlamı |
|---|---|
| `status` | Derlemenin sonucu |
| `machine`, `variant` | Hedef mimari ve derleme çeşidi |
| `dll`, `published` | Üretilen ve yayımlanan DLL |
| `libuv`, `tbb` | İsteğe bağlı kitaplıkların durumu |
| `log` | Ayrıntılı günlüğün yolu |

Günlükte `GXX=`, `MINGW_ROOT=`, `VARIANT=`, `LIBUV=`, `TBB=` ve `ARGS=` satırları, DLL'in hangi araç ve ayarlarla üretildiğini gösterir.

Derleyicinin belirli bir çalışma zamanını kullanması `UXB_NATIVE_RUNTIME_DIR` ortam değişkeniyle sağlanır. Derleyici ile çalışma zamanı uyumsuz olduğunda program derlenebilir, fakat çalışırken eksik işlev hatası verebilir.

### 3.4 `json` — depo bütünlük raporları

Üst düzeydeki `build/json`, yuvaların içindeki `<yuva>/json` ile karıştırılmamalıdır:

| Yol | Konusu |
|---|---|
| `build/json/validate_all/` | **Projenin** bütünlüğü: içerme ilişkileri, komut kaydı, eksik gövdeler, zorunlu testler |
| `build/<yuva>/json/` | **Tek bir programın** derleme belgeleri |

Ana belge `validate_all_gate.json` dosyasıdır (`uxb.validate_all_gate.v2`). `gates` dizisindeki her öğe bir denetimi temsil eder:

```json
{
  "schema": "uxb.validate_all_gate.v2",
  "status": "<genel sonuç>",
  "skip_build": false,
  "gates": [
    { "name": "<denetim adı>", "status": "<sonuç>", "exit_code": 0, "code": "<kod>" }
  ]
}
```

Alt klasörler denetimin alanını belirtir: `frontend`, `backend`, `runtime`, `surface`, `repo`. Aynı adı taşıyan `.json` ve `.csv` çiftleri aynı denetimin iki gösterimidir; biri programlar, diğeri çizelge araçları içindir.

### 3.5 `manual` — erken aşama kayıtları

Derleyici bir hatayı, çıktı yuvasını henüz seçmeden saptayabilir; geçersiz bir komut satırı değeri buna örnektir. Bu durumda yazılacak yuva bulunmadığından kayıt `manual/logs/uxbasic.hata.log` dosyasına gider.

Günlük yaklaşık 60 KB'a ulaştığında `.bak` uzantılı bir yedeğe ayrılır; önceki yedekler `.bak.1` gibi ek numaralarla korunur.

`manual/exe` klasörü, hedef klasörü belirtilmemiş yerel derlemelerin varsayılan yeridir.

### 3.6 `web` ve `scratch`

`web/program`, web arka ucu açık bir hedef almadan çağrıldığında kullanılan varsayılan klasördür; dosyaları Bölüm 8'de açıklanır. Olağan derlemelerde web çıktısı kendi yuvasının içinde, `<yuva>/web` altında bulunur.

`scratch`, geliştiricinin elle gösterdiği geçici çıktılar içindir. Derleyicinin kendiliğinden yazdığı bir yer değildir.

---

## 4. Çalışma yuvaları ve koşu kimliği

**Yuva**, `uxb.exe` programının tek bir çalışmada ürettiği bütün dosyaları koyduğu klasördür. Her `uxb` komutu bir yuva kullanır. Yuvanın adı kaynak programın adından gelmez; `oyun.uxb` da `hesap.uxb` da derlense klasörün adı `son` olur.

Bir örnekle açıklanırsa, proje klasöründe şu komut verilir:

```powershell
bin\uxb.exe bld oyun.uxb
```

Komut bittiğinde sonuç şu klasördedir:

```text
build/
└── son/                          ← yuva budur
    ├── json/run_manifest.json       derlemenin sonucu
    ├── logs/oyun.hata.log           oyun.uxb için hata kaydı
    └── exe/x64_build/program.exe    çalıştırılabilir program
```

Ardından `hesap.uxb` derlenirse çıktı yine `build/son` klasörüne yazılır ve öncekinin yerini alır.

### 4.1 Yuva seçimi

Çıktı kökü şu öncelikle belirlenir:

```text
--out-root   >   --artifact-root   >   --out-dir   >   build
```

Kök belirlendikten sonra yuva seçilir:

```text
YORDAM YuvaSeç(kök, verilen_kimlik)
    EĞER verilen_kimlik VARSA                      # --run-id
        DÖNDÜR kök / verilen_kimlik

    HER ad İÇİN [son, son_2, son_3, … son_64]
        EĞER ad kilidi alınabiliyorsa
            DÖNDÜR kök / ad

    DÖNDÜR kök / <koşu_kimliği>                    # tüm yuvalar dolu
SON
```

Tek bir derleme yapıldığında çıktı her zaman `son` klasöründedir. `son_2` ve sonrakiler, birden çok derleme **aynı anda** çalıştığında açılır. Numara derleme sırasını ya da yeniliği göstermez.

**Yuva adlarına örnekler**

| Durum | Komut | Kullanılan yuva |
|---|---|---|
| Tek derleme | `uxb bld oyun.uxb` | `build/son` |
| Birinci bittikten sonra ikinci derleme | `uxb bld hesap.uxb` | `build/son` |
| Birinci sürerken başlatılan ikinci derleme | `uxb bld hesap.uxb` | `build/son_2` |
| Kimliği verilmiş derleme | `uxb bld oyun.uxb --run-id surum1` | `build/surum1` |
| Kökü değiştirilmiş derleme | `uxb bld oyun.uxb --out-root D:\cikti` | `D:\cikti\son` |

Eşzamanlı iki derlemenin yuva alması şöyle gerçekleşir:

```mermaid
sequenceDiagram
    participant A as Birinci uxb
    participant D as build klasörü
    participant B as İkinci uxb
    A->>D: son.kilit dosyasını açar
    D-->>A: son verildi
    B->>D: son.kilit dosyasını açmayı dener
    D-->>B: kullanımda
    B->>D: son_2.kilit dosyasını açar
    D-->>B: son_2 verildi
    A->>D: işi biter, son bırakılır
    B->>D: işi biter, son_2 bırakılır
```

Sonuçta `son_2` klasöründeki çıktı `son` klasöründekinden daha yeni ya da daha eski olabilir. Hangisinin aranan derlemeye ait olduğu `run_manifest.json` içindeki `source` alanından anlaşılır.

### 4.2 Kilit dosyaları

`son.kilit`, `son_2.kilit` gibi dosyalar 0 baytlıktır. Kilidi oluşturan, dosyanın varlığı değil, çalışan derleyicinin dosyayı açık tutmasıdır. Derleyici kapandığında kilit bırakılır; dosyanın klasörde kalması yuvanın dolu olduğunu göstermez.

### 4.3 Koşu kimliği

```text
AA_GG_YYYY_SS_DD_ss_mmm_p<PID>

AA_GG_YYYY   ay, gün, yıl
SS_DD_ss     saat, dakika, saniye
mmm          milisaniye
p<PID>       işletim sisteminin süreç numarası
```

Tarihler **ay–gün–yıl** sırasındadır; günlüklerdeki tarihlerde de aynı sıra kullanılır.

### 4.4 Koşu defteri

`calisma_gunlugu.tsv`, `--run-id` verilmeden yapılan her koşu için bir satır tutar. Sütunlar sekmeyle ayrılır:

| Sıra | Sütun | Örnek biçim |
|---|---|---|
| 1 | Tarih ve saat | `AA-GG-YYYY SS:DD:ss` |
| 2 | Yuva | `son` |
| 3 | Koşu kimliği | `<koşu_kimliği>` |
| 4 | Çalışma klasörü | `<tam yol>` |
| 5 | Komut satırı | `bld <kaynak>.uxb …` |

Bir yuvanın içeriğini hangi komutun ürettiği bu defterden bulunur.

### 4.5 Üzerine yazma ve eski dosyalar

Yuva yeniden kullanıldığında:

- Koşunun ürettiği JSON belgeleri eskilerinin üzerine yazılır.
- Koşunun **üretmediği** belgeler, önceki koşudan olduğu gibi kalır.
- Sürekli günlükler dosya sonuna eklenerek birikir.

Bu nedenle bir belgenin son koşuya ait olduğu, kimlik karşılaştırmasıyla doğrulanır:

```text
YORDAM BelgeGüncelMi(yuva, belge)
    güncel ← oku(yuva/json/run_manifest.json).run_id
    kimlik ← belge.run_id YOKSA belge.session_id

    EĞER kimlik VARSA
        DÖNDÜR kimlik = güncel

    # Kimlik taşımayan belgelerde değiştirilme zamanı kullanılır
    DÖNDÜR belge.değiştirilme_zamanı ≥ koşu_kimliğindeki_başlangıç(güncel)
SON
```

Bu davranışın sonucu bir örnekle görülebilir. Önce hatalı bir program derlenir ve `logs/parse_errors.txt` oluşur. Hata düzeltilip program yeniden derlenir; bu kez derleme başarılıdır ve hata listesi yazılmaz. Eski `parse_errors.txt` ise yerinde durur. Yalnız bu dosyaya bakan biri, düzeltilmiş hatanın sürdüğünü sanabilir. Doğru yöntem önce `run_manifest.json` dosyasındaki `status` alanını okumaktır.

Kesin ayrım gerektiğinde derleme `--run-id <ad>` ile yeni bir klasöre yapılır.

---

# İkinci Kısım — Program Derleme Çıktıları

## 5. Derleme hattı

Kaynak program sırayla aşamalardan geçer. Bir aşama başarısız olursa hat durur ve sonraki aşamaların belgeleri üretilmez.

```mermaid
flowchart TD
    A["Kaynak yükleme<br/>SOURCE_LOAD"] --> B["Önişlemci<br/>PREPROCESSOR"]
    B --> C["Sözcükleyici<br/>LEXER"]
    C --> D["Ayrıştırıcı<br/>PARSER"]
    D --> E["Anlam denetimi<br/>SEMANTIC"]
    E --> F["AST yorumlayıcı<br/>AST_INTERPRETER"]
    E --> G["MIR kurma ve doğrulama<br/>MIR_BUILD"]
    G --> H["MIR yorumlayıcı"]
    G --> I["x64 programı<br/>X64_BUILD"]
    G --> K["JavaScript"]
    G --> L["WebAssembly"]
```

Bu düzen, hatanın yerini bulmayı kolaylaştırır. Örneğin `ast.json` oluşmuş, `mir` klasörü oluşmamışsa program okunmuş ve çözümlenmiş, fakat ara gösterime dönüşmeden durmuştur. Aşağıdaki tablo her aşamanın işini ve bıraktığı izi gösterir.

| Aşama | Görevi | Başlıca çıktısı |
|---|---|---|
| Kaynak yükleme | Dosyayı okur | `frontend/source/original_source.uxb` |
| Önişlemci | İçerme ve yönergeleri uygular | `frontend/preprocess/preprocessed.uxb` |
| Sözcükleyici | Metni sözcük birimlerine ayırır | `frontend/lexer/tokens.json` |
| Ayrıştırıcı | Söz dizimi ağacını kurar | `frontend/parser/ast.json` |
| Anlam denetimi | Adları, türleri ve kuralları denetler | `semantic/*.json` |
| MIR kurma | Ortak ara gösterimi üretir ve doğrular | `mir/*.json` |
| Arka uç | Hedefe özgü kodu üretir | `asm`, `exe`, `web` |
| Yorumlama | Programı doğrudan çalıştırır | `execution/*` |

MIR, kaynak program ile hedef kod arasındaki ortak ara gösterimdir. x64, JavaScript ve WebAssembly çıktıları aynı MIR'den üretilir.

**Aşamaların süreye katkısı.** Küçük bir programın `bld` komutuyla derlenmesinde ölçülen süreler şöyledir:

```mermaid
pie showData
    title Küçük bir programın derlenmesinde aşama süreleri (milisaniye)
    "x64 üretimi ve bağlama" : 24007
    "Anlam denetimi" : 888
    "Ayrıştırıcı" : 636
    "Sözcükleyici" : 231
    "MIR kurma" : 187
    "Kaynak yükleme" : 144
    "Önişlemci" : 109
```

Sürenin neredeyse tamamı NASM, bağlayıcı ve DLL kopyalama gibi dış araçlarda geçmiştir. Rakamlar bilgisayara ve programa göre değişir; genel dağılım ise küçük programlarda benzerdir. Bu nedenle geliştirme sırasında önce `run` ile denemek, yürütülebilir dosyayı sonra üretmek zaman kazandırır.

### 5.1 Komuta göre oluşan klasörler

| Komut | `frontend`, `semantic` | `mir` | `execution` | `asm`, `exe` | `web` |
|---|:---:|:---:|:---:|:---:|:---:|
| `run` (varsayılan AST) | ● | – | ● | – | – |
| `mir` | ● | ● | – | – | – |
| `bld` | ● | ● | – | ● | – |
| `jsw` | ● | ● | – | – | ● |
| `wat` | ● | ● | – | – | ● |

`mir` komutu ara gösterimi üretip doğrular, programı çalıştırmaz. Programı MIR yorumlayıcısıyla çalıştırmak için `run … --interpreter-backend MIR` kullanılır.

### 5.2 Duran aşamaya göre bulunan belgeler

| Hata aşaması | `tokens.json` | `ast.json` | `symbols.json` | `mir/` | Hedef çıktı |
|---|:---:|:---:|:---:|:---:|:---:|
| Önişlemci | – | – | – | – | – |
| Sözcükleyici | ● | – | – | – | – |
| Ayrıştırıcı | ● | ● | – | – | – |
| Çalıştırma (`run`, AST) | ● | ● | ● | – | – |
| Hata yok (`bld`) | ● | ● | ● | ● | ● |

`run_manifest.json`, `diagnostics`, `live`, `runtime_route_matrix.json` ve `logs`, tabloda gösterilen bütün durumlarda bulunur.

---

## 6. Yuvanın iç yapısı

Yuva, içeriğin türüne göre düzenlenmiştir. Makinelerin okuyacağı belgeler `json`, insanların satır satır okuyacağı kayıtlar `logs`, çalıştırılacak ürünler `exe` ve `web` altındadır. Bir hata aranırken `json/diagnostics` ile `logs`, bir ürün aranırken `exe` ya da `web` açılır.

```text
<yuva>/
├── json/
│   ├── run_manifest.json       koşunun künyesi
│   ├── frontend/               kaynak, önişlemci, sözcük, söz dizimi
│   ├── semantic/               simge, tür, yerleşim, sabit listesi
│   ├── type_binding/           tür dönüştürme ve çıkarımı
│   ├── mir/                    ortak ara gösterim
│   ├── backend/                hedef kod üretimi raporları
│   ├── execution/              yorumlayıcı sonuçları
│   ├── diagnostics/            hata ve uyarılar
│   ├── live/                   aşama izleri, süreler, düzenleyici tanıları
│   ├── runtime/                çalışma zamanı hizmet eşlemesi
│   ├── build/                  etkin dış bağlama planı
│   ├── close_gates/            kapsam denetimleri
│   └── reports/                tanı kapısı raporu
├── logs/                       metin günlükleri
├── asm/                        üretilen assembly
├── exe/x64_build/              yerel program paketi
├── web/                        JavaScript ve WebAssembly çıktıları
└── generated/                  kaynak içindeki üretim bloklarının dosyaları
```

Klasörler yalnız gerektiğinde oluşur; bir klasörün bulunmaması tek başına hata göstermez.

### 6.1 Bir yuvanın okunma sırası

```text
YORDAM YuvayıOku(yuva)
    künye ← oku(yuva/json/run_manifest.json)

    DURUM künye.status
        "PASS"     → çıktıları aç (exe, web ya da execution)
        "FAIL"     → oku(yuva/json/diagnostics/error_summary.json)
        "RUNNING"  → oku(yuva/logs/layer_events.log)
                     son BEGIN satırını bul
    SON
SON
```

Yordamın üç dalı üç farklı duruma karşılık gelir. `PASS` durumunda derleyici işini bitirmiştir; kalan sorun varsa üretilen programdadır. `FAIL` durumunda derleyici hatayı bulmuş ve kaydetmiştir. `RUNNING` durumunda ise derleyici ya hâlâ çalışıyordur ya da sonucu yazamadan kapanmıştır.

### 6.2 Kaynak programdan üretilen dosyalar

`generated` klasörü, kaynak içindeki `%%GEN_BLOCK` ve `%%GEN_FILE` yönergelerinin ürettiği dosyaları taşır. Ad verilmezse `generated.txt` kullanılır. Yönergenin gösterdiği blok bulunamazsa dosya boş oluşturulur ve uyarı kaydedilir.

---

## 7. Yerel program paketi

`bld` komutu Windows için yürütülebilir program üretir.

```mermaid
flowchart LR
    M["MIR"] --> A["program.asm"]
    A -->|"NASM"| O["obj/program.obj"]
    O -->|"bağlayıcı"| E["program.exe"]
    R["uxb_runtime.dll<br/>ve bağımlıları"] -->|"çalışma anında yüklenir"| E
```

Üretim üç adımdan oluşur. Önce derleyici programı assembly metnine çevirir. NASM bu metni makine kodu içeren nesne dosyasına dönüştürür. Bağlayıcı nesne dosyasını gerekli kitaplıklarla birleştirerek `program.exe` dosyasını oluşturur. Her adımın dosyası klasörde kaldığından, zincirin nerede koptuğu görülebilir.

| Dosya | Görevi |
|---|---|
| `program.asm` | Assembly metni |
| `obj/program.obj` | Makine koduna çevrilmiş, henüz bağlanmamış nesne |
| `program.exe` | Çalıştırılabilir program |
| `program_link_args.rsp` | Bağlayıcıya verilen seçenekler |
| `build_program.bat` | Assembly'yi nesneye çevirir |
| `link_program.bat` | Nesneyi bağlar ve DLL'leri kopyalar |
| `build_all.bat` | Önceki iki adımı sırayla yürütür |
| `build_all.stdout.txt` | Araçların olağan iletileri |
| `build_all.stderr.txt` | Araçların hata iletileri |
| `codegen_status_report.md` | Kod üretimi özeti |
| `uxb_loader_probe.exe` | DLL'in yüklenebildiğini sınayan yardımcı program |
| `uxb_runtime.dll` ve diğer DLL'ler | Çalışma zamanı ve bağımlıları |
| `interop/` | Dış C, C++ ve assembly parçalarının derleme planı |

Yuvanın `asm/x64_mir/output.asm` dosyası arka ucun ürettiği assembly'dir. `exe/x64_build/program.asm` ise paketin derlenen kopyasıdır; bağlama sorunlarında ikinci dosya esas alınır.

**Üretilen betiklerin çalışması.** `build_all.bat`, `build_program.bat` ve `link_program.bat` her derlemede yeniden yazılır. Üçü birlikte aşağıdaki işi yapar:

```text
YORDAM build_all
    ÇALIŞTIR build_program                      # hata verirse dur
        toolchain.env.bat dosyasını yükle       # NASM ve gcc yolları
        NASM: program.asm → obj/program.obj
        VARSA interop/ffi_resolver.c dosyasını derle
        VARSA interop/build_import.bat ile dış kaynakları derle

    ÇALIŞTIR link_program                       # hata verirse dur
        bağlayıcı: program_link_args.rsp → program.exe
        uxb_runtime.dll ve bağımlı DLL'leri kopyala
        uxb_loader_probe.exe derle
        uxb_loader_probe.exe ile DLL'in yüklendiğini sına
SON
```

`program_link_args.rsp` içindeki nesne yolu görelidir (`obj/program.obj`). Bağlama bu nedenle paketin kendi klasöründe yapılmalıdır; betikler çalışma klasörünü kendileri değiştirir. Komut başka bir klasörden elle verilirse bağlayıcı dosyayı bulamaz ya da o klasördeki aynı adlı başka bir dosyayı kullanır.

### 7.1 Dağıtım

`program.exe` tek başına taşınmaz. Çalışması için aynı klasördeki DLL'ler gerekir:

```text
YORDAM ProgramıPaketle(yuva, hedef)
    kaynak ← yuva/exe/x64_build
    kopyala(kaynak/program.exe, hedef)
    kopyala(kaynak/*.dll, hedef)
    # .asm, .obj, .bat, .rsp ve interop dağıtıma girmez
SON
```

### 7.2 Üretim hatasının yeri

| Belirti | Duran adım | İncelenecek dosya |
|---|---|---|
| `program.asm` yok | Kod üretimi | `json/diagnostics/all_diagnostics.json` |
| `program.asm` var, `program.obj` yok | NASM | `build_all.stderr.txt` |
| `program.obj` var, `program.exe` yok | Bağlama | `build_all.stderr.txt`, `program_link_args.rsp` |
| `program.exe` var, açılmıyor | DLL yükleme | Aynı klasördeki DLL'ler, `uxb_loader_probe.exe` |

Tablo, dosyaların son koşuya ait olduğu doğrulandıktan sonra kullanılır (Bölüm 4.5).

---

## 8. Web çıktıları

| Dosya | Üretildiği durum | Görevi |
|---|---|---|
| `web/js/output.js` | `jsw` | Programın JavaScript karşılığı |
| `web/js/ux_runtime.js` | `jsw` | JavaScript çalışma zamanı |
| `web/wasm/output.wat` | `wat` | WebAssembly'nin okunabilir metni |
| `*.wasm` | `wat … --emit-wasm` | WebAssembly ikilisi |
| `run_wasm.js` | `wat … --emit-wasm` | İkiliyi Node.js altında başlatır |
| `ux_wasm_runtime.js` | `wat … --emit-wasm` | WebAssembly çalışma zamanı |
| `web/browser/manifest.json` | `wat` | Modülün içe ve dışa aktardığı adlar |

Web hedeflerinde ürün tek bir EXE değildir. Program dosyası ile çalışma zamanı dosyası birlikte bulunur; birincisi programın mantığını, ikincisi yazdırma, metin ve dizi gibi hizmetleri taşır. DLL çağıran bir program web hedeflerine çevrilemez. Derleyici bu durumda dosya üretmek yerine `NATIVE_ONLY_UNSUPPORTED_ON_JS` gibi açık bir ret iletisi verir.

`.wat` metni doğrudan çalışmaz; `wat2wasm` aracı onu `.wasm` ikilisine dönüştürür. Çalışma zamanı dosyaları programla birlikte taşınmalıdır.

---

# Üçüncü Kısım — Belge ve Günlük Biçimleri

## 9. JSON belgelerinin ortak biçimi

JSON belgeleri düz metindir ve herhangi bir metin düzenleyicisiyle açılabilir. İçerik, alan adı ve değer çiftlerinden oluşur. Süslü ayraçlar bir nesneyi, köşeli ayraçlar bir listeyi gösterir. Bu belgelerde aranan bilgi çoğu kez üç alandadır: belgenin türünü bildiren `schema`, sonucu bildiren `status` ve belgeyi koşuya bağlayan `run_id`.

### 9.1 Standart zarf

Belgelerin çoğu ortak bir başlık taşır. Belgeye özgü içerik `payload` alanındadır:

```json
{
  "schema": "uxb.artifact.standard.v1",
  "schema_version": "uxb-artifact-standard-1",
  "run_id": "<koşu_kimliği>",
  "session_id": "<koşu_kimliği>",
  "source_hash": "<8 haneli özet>",
  "tool_version": "uXBasic <sürüm>",
  "layer_name": "<üreten katman>",
  "status": "PASS",
  "diagnostics_count": 0,
  "started_at": "AA-GG-YYYY SS:DD:ss",
  "ended_at": "AA-GG-YYYY SS:DD:ss",
  "payload": { }
}
```

| Alan | Yorumu |
|---|---|
| `run_id`, `session_id` | Belgenin ait olduğu koşu; belgeleri eşlemede kullanılır |
| `source_hash` | Yazan katmanın gördüğü metnin 32 bit FNV-1a özeti. Aynı koşunun belgelerinde farklı olabilir; `811C9DC5` özetlenecek metin verilmediğini gösterir |
| `layer_name` | Belgeyi üreten katman; genel komut satırı çıktılarında `CLI_ARTIFACT` |
| `status` | Belgenin sonucu |
| `diagnostics_count` | Kaydedilen tanı sayısı |

### 9.2 Üç gösterim biçimi

| Biçim | Tanınması | Görüldüğü yer |
|---|---|---|
| Zarflı | `payload` alanı vardır | Başarılı koşuların belgelerinin çoğu |
| Düz nesne | Kendi `schema` ya da `schema_version` alanı vardır, `payload` yoktur | Tanı, iz ve arka uç raporları; hatayla biten koşuların bazı belgeleri |
| Düz dizi | Dosya `[` ile başlar | Sözcükleyici hatasında sözcük ve tanı listeleri |

Belgeleri okuyan bir program üçünü de kabul etmelidir:

```text
YORDAM Belgeİçeriği(dosya)
    b ← json_çözümle(dosya)
    EĞER b bir dizi İSE          DÖNDÜR b
    EĞER b içinde "payload" VARSA DÖNDÜR b.payload
    DÖNDÜR b
SON
```

Aynı adlı belgenin biçimi koşunun sonucuna göre değişebilir. Örneğin `ast.json` başarılı koşuda zarflı, çalışma hatasında düz nesne olarak yazılır. Bu nedenle okuyucu biçimi dosya adından değil, içerikten belirlemelidir.

### 9.3 Durum değerleri

| Değer | Anlamı |
|---|---|
| `PASS`, `OK`, `ok` | Başarılı |
| `FAIL`, `fail` | Başarısız |
| `RUNNING` | Koşu başladı, bitiş kaydı yazılmadı |
| `SKIPPED` | Bu koşuda uygulanmadı |

Yazım belgeye göre değiştiğinden karşılaştırma büyük–küçük harfe duyarsız yapılır.

### 9.4 Yol gösterimi

JSON'da ters bölü `\\` biçiminde yazılır. `run_manifest.json` başarı biçimi ile sözcük belgelerinin bazı yol alanlarında ters bölü iki kez kaçışlanır; çözümlenen değerde `C:\\klasör` görünür. Yolu kullanan araç, ardışık ters bölüleri teke indirmelidir.

---

## 10. JSON belgeleri kataloğu

Bu bölümdeki örnekler yalnız belgeye özgü içeriği gösterir. Yollar aksi belirtilmedikçe `<yuva>/json/` klasörüne göredir.

Belgeler derleme hattının sırasıyla anlatılmıştır: önce koşunun künyesi, ardından ön uç, anlam, MIR, arka uç ve çalıştırma belgeleri, en sonda tanı ve izleme kayıtları gelir. Bir hata aranırken bu sıranın tersinden başlanır; önce tanı belgeleri, sonra gerekirse önceki aşamaların ayrıntıları okunur.

### 10.1 Koşu künyesi — `run_manifest.json`

Bir koşu incelenirken açılacak ilk belgedir. Ortak başlığa ek olarak `report_schema: uxb.run_report.v1` taşır ve iki biçimi vardır.

**Başarılı koşu**

| Alan | Anlamı |
|---|---|
| `stages` | `parse`, `semantic`, `mir_build_opt` aşamalarının sonucu |
| `execution` | Çalıştırma kipi ve x64 üretim seçenekleri |
| `routing.codegen_source` | Kod üretiminin izlediği yol |
| `codegen_policy.requested_source` | İstenen kod üretim kaynağı |
| `codegen_policy.actual_emitter` | Fiilen kullanılan üretici |
| `codegen_policy.fallback_used`, `fallback_reason` | Yedek yola geçilip geçilmediği ve nedeni |
| `outputs` | Planlanan çıktı yolları |

`outputs` planlanan yolları bildirir; dosyanın gerçekten oluştuğunu kanıtlamaz. Assembly için `asm/x64/output.asm` yazılıyken dosya `asm/x64_mir/output.asm` konumunda bulunabilir.

**Başlangıç ve hata**

```json
{
  "report_schema": "uxb.run_report.v1",
  "status": "FAIL",
  "source": "<kaynak yolu>",
  "phase": "parser",
  "message": "PARSER_DIAGNOSTIC: [PARSER_STMT_FAIL] [2:11] missing )",
  "completion_recorded": true,
  "exit_code": 1,
  "diagnostics": { "all": "<yol>", "vscode": "<yol>" }
}
```

`status` alanı `RUNNING`, `completion_recorded` alanı `false` ve `exit_code` alanı `null` ise derleyici sürüyor ya da beklenmedik biçimde sonlanmıştır.

Önişlemci hatasında `exit_code` ile sürecin gerçek çıkış kodu farklı olabilir (belgede 1, süreçte 2). Otomasyonda sürecin çıkış kodu esas alınır.

### 10.2 Ön uç belgeleri — `frontend/`

Ön uç, kaynak metni okuyup yapısını çıkaran bölümdür. Belgeleri şu soruyu yanıtlar: Derleyici yazılan programı nasıl gördü? Kaynakta doğru görünen bir satır hata veriyorsa `preprocessed.uxb` dosyasındaki karşılığına bakılır; önişlemci yönergeleri uygulandıktan sonra satır değişmiş olabilir.

| Belge | Şema | İçerik |
|---|---|---|
| `preprocess/preprocess_result.json` | `uxb.preprocess.result.v1` | Hedef, blok ve varlık sayıları, satırların kaynak dosyası (`sourceOrigins`) |
| `lexer/tokens.json` | Dizi | Sözcük birimleri |
| `lexer/lexer_diagnostics.json` | Dizi ya da hata nesnesi | Sözcükleyici tanıları |
| `parser/ast.json` | `uxb.ast.v1` | Söz dizimi ağacı |
| `parser/parser_diagnostics.json` | `uxb.parser_diagnostics.v1` | `ok`, `error_count`, `errors` |
| `parser/surface_contract.json` | `uxb.parser_surface_contract.v1` | Kullanılan dil yapılarının destek durumu |
| `lexer_numeric_literal_gate.csv` | CSV | Sayı yazımlarının denetimi |
| `parser_surface_coverage_gate.csv` | CSV | Dil yapılarının ayrıştırma kapsamı |

**Sözcük birimi**

| Alan | Anlamı |
|---|---|
| `kind`, `tokKind`, `tokenKind` | Sözcüğün türü |
| `rawLexeme` | Kaynakta yazıldığı biçim |
| `canonicalLexeme` | Derleyicinin kullandığı ölçünlü biçim |
| `lineNo`, `colNo` | Satır ve sütun |
| `offset`, `length` | Metin içindeki başlangıç ve uzunluk |
| `numericBase`, `numericSuffix` | Sayılarda taban ve tür eki |

**Söz dizimi ağacı.** `root` düğümünden başlar. Düğümlerde `index`, `kind` (düğüm türü), `value`, `op` (işleç), `line`, `column` ve `parent` alanları bulunur.

**Konum aktarımı.** İçerilen dosyalar tek metinde birleştiğinden, birleşik metindeki satır özgün dosyadaki satırdan farklı olabilir. `sourceOrigins` her bölümün geldiği dosyayı ve satırı saklar.

### 10.3 Anlam belgeleri — `semantic/` ve `type_binding/`

| Belge | Şema | Cevapladığı soru |
|---|---|---|
| `symbols.json` | `uxb.symbol_table.snapshot.v1` | Programda hangi adlar tanımlı? |
| `types.json` | `uxb.semantic.types.v1` | Hangi türler tanımlı? |
| `layouts.json` | `uxb.semantic.layouts.v2` | Kayıt alanları bellekte nasıl yerleşiyor? |
| `enums.json` | `uxb.semantic.enums.v1` | Hangi sabit listeleri var? |
| `semantic_diagnostics.json` | `uxb.semantic_diagnostics.v1` | Hangi anlam hataları bulundu? |
| `type_cast_report.json` | `uxb.type_binding.type_cast_report.v1` | Hangi tür dönüşümleri var? |
| `type_infer_report.csv` | CSV | İşlevlerin dönüş türü ve bağımsız değişken kuralı nedir? |

Anlam denetimi, yazımı doğru olan programın kurallara da uyup uymadığını sınar. `toplam = 5` yazım bakımından doğrudur; `toplam` hiç tanımlanmamışsa ya da bir sabitse anlam bakımından hatalıdır. Tanımsız ad hatalarında `symbols.json` özellikle yararlıdır: aranan ad listede yoksa derleyici onu tanımamıştır.

`symbols.json` içindeki bir kayıt:

```json
{ "index": 0, "name": "I", "kind": "SYM_VAR",
  "type_name": "TYPE_I32", "scope_id": 0, "ast_node": 2 }
```

`scope_id` adın görünürlük alanını, `ast_node` söz dizimi ağacındaki yerini belirtir. Adlar büyük harfe çevrilmiş olarak saklanır.

### 10.4 MIR belgeleri — `mir/`

| Belge | İçerik |
|---|---|
| `semantic_mir.json` | Programın ara gösterimi |
| `canonical_mir.json` | Arka uçlar için ölçünlü biçim |
| `mir_verify_semantic.json` | `builder_ok`, `storage_ok`, `verifier_ok` ve hata listesi |
| `mir_verify_canonical.json` | Geçersiz komut ve eksik konum sayıları |
| `mir_opt_report.json` | İyileştirme sonrası özet |
| `mir_dump.json` | Tam döküm; yalnız `--dump mir` ile |

MIR, programı küçük ve sıralı işlemlere ayırır. Kaynaktaki tek bir satır, birkaç MIR komutuna dönüşebilir. Belgeler çoğunlukla derleyici geliştiricilerine yöneliktir; kullanıcı açısından asıl önemli olan, doğrulama belgelerinin başarılı olmasıdır.

Ara gösterim üç düzeylidir:

```text
modül
├── globals / global_types          genel değişkenler
└── functions[]
    ├── name, params, return_type
    └── blocks[]
        ├── id, is_entry, is_exit
        └── instructions[]
            └── opcode, result, operands
```

`opcode` yapılacak işi, `operands` girdileri, `result` sonucun yazıldığı yeri belirtir.

### 10.5 Arka uç belgeleri — `backend/`

| Belge | Kapsam |
|---|---|
| `backend_matrix.json` | Dil yapılarının hedeflere göre destek çizelgesi |
| `x64_mir/report.json` | Assembly üretiminin yolu ve sonucu |
| `x64/exe_artifact_manifest.json` | Yerel programın dosyaları ve üretim komutları |
| `x64/mir_x64_required_opcode_gate.json` | Gerekli MIR komutlarının x64 desteği |
| `js/report.json`, `wasm/report.json` | Web hedefinin sonucu |
| `<hedef>/opcode_coverage.csv` | Web hedefinin MIR komut kapsamı |

Arka uç raporları iki soruyu ayırır: Derleyici hedefi destekliyor mu, ve bu koşuda dosyayı gerçekten üretti mi? `backend_matrix.json` birincisini, `report.json` ikincisini yanıtlar.

Web hedeflerinin raporu:

```json
{
  "schema": "uxb.backend_result.v1",
  "target": "js",
  "status": "PASS",
  "code": 0,
  "emitted_path": "<yuva>/web/js/output.js",
  "aux_path": "",
  "external_tool": "",
  "error": "",
  "verification": {
    "mir_static_passed": true,
    "mir_interpreter_passed": false
  }
}
```

`mir_interpreter_passed: false`, programın bu koşuda MIR yorumlayıcısıyla ayrıca doğrulanmadığını bildirir. Sonucu `status` belirler.

`exe_artifact_manifest.json` aynı yolu iki adla verebilir (`exePath` ve `exe_path` gibi); değerler eşdeğerdir.

### 10.6 Çalıştırma belgeleri — `execution/`

Yalnız `run` komutunda oluşur.

Bu klasör, programın çalışırken ne yaptığını kaydeder. Derleme hatası olmayan fakat yanlış sonuç veren bir programda önce `program_output` metni, ardından `error_text` alanı okunur.

| Dosya | İçerik |
|---|---|
| `ast_exec_result.json`, `mir_exec_result.json` | Yorumlayıcının tam sonucu |
| `*_stdout.txt` | Olağan çıktı |
| `*_stderr.txt` | Hata çıktısı |
| `*_program_output.txt` | Programın kullanıcıya gösterdiği metin |
| `runtime_trace.json` | Hangi yorumlayıcının çalıştığı |
| `interpreter_compare.json` | İki yorumlayıcının karşılaştırması; yalnız ikisi birlikte istendiğinde |

```json
{
  "schema_version": "uxb-interpreter-exec-result-2",
  "layer_name": "AST_INTERPRETER",
  "status": "PASS",
  "stdout": "toplam=6\r\n",
  "stderr": "",
  "result_type": "AST_RUNTIME",
  "return_value": "PASS",
  "runtime_service_calls": 0,
  "error_text": ""
}
```

### 10.7 Tanı belgeleri — `diagnostics/`

`all_diagnostics.json` (`uxb.diagnostics.v1`) bütün tanıları, `error_summary.json` (`uxb.error_summary.v1`) sayıları ve ilk hatayı içerir.

Bir hata için bakılacak ilk ayrıntılı belge budur. Özet belge “kaç hata var ve ilki ne?” sorusunu, tam belge “her hata nerede ve neden oluştu?” sorusunu yanıtlar.

| Tanı alanı | Anlamı |
|---|---|
| `code` | Hata kodu |
| `severity` | `info`, `warning`, `error` ya da `fatal` |
| `layer`, `phase` | Tanıyı üreten katman ve aşama |
| `occurrences` | Aynı tanının yinelenme sayısı |
| `message_tr`, `message_en` | Türkçe ve İngilizce ileti |
| `source.file`, `line`, `col`, `length` | Kaynaktaki konum |
| `source.known` | Konumun kesin olup olmadığı |
| `hint_tr`, `hint_en` | Ek ipucu |

`error_limit` toplanacak hata sayısının üst sınırıdır; varsayılan değer 20'dir. `error_limit_reached: true` ise listede yer almayan başka hatalar da bulunabilir.

### 10.8 İzleme belgeleri — `live/`

| Belge | İçerik |
|---|---|
| `session_live.json` | Koşunun olayları; `BEGIN`, `START`, `META`, `METRIC`, `END` evreleri |
| `layer_timing.json` | Aşamaların milisaniye cinsinden süresi |
| `vscode_diagnostics.json` | Kod düzenleyicileri için tanı listesi |
| `ast_interpreter_live.json`, `mir_interpreter_live.json` | Yorumlayıcı izi |

`layer_timing.json` içinde bir aşama iki satırla (`ok` ve `OK`) yer alabilir. Bunlar aynı işin iki ölçümüdür; süreleri toplanmaz.

İzleme belgeleri başarım incelemesinde kullanılır. Derleme yavaşladığında `layer_timing.json` içindeki en büyük süre, incelenecek aşamayı gösterir. `vscode_diagnostics.json` ise kod düzenleyicisinin hatalı yeri işaretlemesi içindir.

**Satır numarası farkı**

| Belge | Satır başlangıcı | Kaynağın 2. satırı |
|---|---|---|
| `all_diagnostics.json` | 1 | `"line": 2` |
| `vscode_diagnostics.json` | 0 | `"line": 1` |

### 10.9 Yardımcı denetim belgeleri

| Belge | Görevi |
|---|---|
| `runtime/runtime_route_matrix.json` | Çalışma zamanı hizmetlerinin imzası ve hedeflere göre durumu |
| `build/active_bind_plan.json`, `.txt` | Etkin dış işlev bağlamaları |
| `close_gates/*` | AST, MIR ve hedefler arasındaki kapsam denetimi |
| `reports/adim16_diagnostics_gate.json`, `.md` | Tanı sisteminin öz denetimi |

Bu belgeler derleyicinin yeteneklerini gösterir. Bir programın hatası aranırken önce `diagnostics` klasörüne bakılır.

---

## 11. Günlük dosyaları

Günlükler `<yuva>/logs/` klasöründedir.

JSON belgeleri koşunun sonucunu, günlükler ise olayların sırasını gösterir. Program beklenmedik biçimde kapandığında JSON belgelerinin bir bölümü yazılmamış olabilir; günlük satırları olay anında eklendiği için son durumu anlamaya yardımcı olur.

| Dosya | Okuyucusu | İçerik |
|---|---|---|
| `<kaynak_adı>.hata.log` | Kullanıcı, geliştirici | Kaynağa ait hata ve bilgi kayıtları |
| `uxbasic.hata.log` | Geliştirici | Kaynak adı bilinmeden önceki kayıtlar |
| `uxbasic.log` | Kullanıcı | Oturumun kısa özeti |
| `layer_events.log` | Geliştirici | Aşamaların başlangıç ve bitişi |
| `parse_errors.txt` | Kullanıcı | Numaralı söz dizimi hataları |
| `adim5_gate.*`, `adim5_*.csv` | Geliştirici | Tür ve bellek yerleşimi denetimi |

`<kaynak_adı>.hata.log` başarılı koşuda da oluşabilir; dosyanın varlığı hata olduğunu göstermez. Seviye alanı belirleyicidir.

### 11.1 Hata günlüğü

Yapısal kayıt:

```text
[AA-GG-YYYY SS:DD:ss] [SEVİYE] [KOD] class=<sınıf> source_file=<yol>
source_line=<satır> source_col=<sütun> source_known=<true|false>
phase=<aşama> msg=<ileti> details=<ayrıntı>
```

Genel kayıt:

```text
[AA-GG-YYYY SS:DD:ss] [SEVİYE] [E.xxxx] class=<sınıf> module=<derleyici modülü>
module_line=<n> module_col=<n> source_file=<yol> source_line=<satır>
source_col=<sütun> msg=<genel açıklama> details=api=<arayüz> raw=<ham ileti>
```

Her kayıt dosyada tek satırdır; burada okunabilirlik için bölünmüştür.

| Alan | Yorumu |
|---|---|
| `SEVİYE` | `INFO`, `ERROR`; Türkçe iletilerde `HATA` |
| `module` | Kaydı yazan derleyici modülü; kullanıcının programı değildir |
| `source_*` | Kullanıcının programındaki konum |
| `msg` | Kodun genel açıklaması |
| `raw`, `details` | Olaya özgü ayrıntı |

Aynı hata iki satırda bulunabilir: biri özel kodla yazılmış yapısal kayıt, diğeri `E.xxxx` sınıf koduyla yazılmış genel kayıttır. Bunlar iki ayrı hata değildir.

Bir satırı okurken izlenecek sıra şudur: önce seviye, sonra kod, ardından `source_line` ve en son `raw` alanı. `module` alanındaki `.fbs` dosyası derleyicinin kendi kaynağıdır; kullanıcının düzeltmesi gereken yer değildir.

```text
[12-31-2026 16:17:35] [ERROR] [PARSER_DIAGNOSTIC] … source_line=2 source_col=11 …
 ay-gün-yıl  saat      seviye   hata kodu            satır          sütun
```

### 11.2 Aşama günlüğü

```text
BEGIN|<AŞAMA>|<kaynak ya da hedef>
END|<AŞAMA>|ok|<özet>
DIAG|<AŞAMA>|<KOD>|<ileti>
END|<AŞAMA>|fail|<ileti>
```

Başarılı bir yerel derleme:

```text
BEGIN|LEXER|<kaynak>
END|LEXER|ok|tokens=32
BEGIN|PARSER|<kaynak>
END|PARSER|ok|ast_nodes=21
BEGIN|SEMANTIC|<kaynak>
END|SEMANTIC|ok|semantic pass complete
BEGIN|MIR_BUILD|<kaynak>
END|MIR_BUILD|ok|mir module ready
BEGIN|X64_BUILD|<hedef>
END|X64_BUILD|ok|x64 build complete
```

Bitiş satırı bulunmayan son `BEGIN`, derleyicinin durduğu aşamayı gösterir. Sözcükleyici hatasında da `END` satırı yazılmaz; aşama `DIAG` satırıyla biter. JavaScript ve WebAssembly üretimi bu günlüğe ayrı bir aşama yazmaz; sonuçları `backend/<hedef>/report.json` belgesindedir.

### 11.3 Söz dizimi hata listesi

```text
uXBasic parse error report
source: <kaynak yolu>
error_count: <sayı>
------------------------------------------------------------------------
1. [<KOD>] [<satır>:<sütun>] <ileti>
------------------------------------------------------------------------
summary: <özet>
```

Bu dosya söz dizimi hatalarının en kolay okunan listesidir. Her satır bir hatayı, köşeli ayraçtaki iki sayı satırı ve sütunu gösterir.

Dosya yalnız ayrıştırma hatasında yazılır. Sonraki başarılı koşu eski dosyayı kaldırmaz.

### 11.4 Çıktı kanalları

Kanalların ayrı olması, program çıktısının derleyici iletileriyle karışmamasını sağlar. Çıktı dosyaya yönlendirildiğinde ekranda yalnız tanılar kalır:

```powershell
bin\uxb.exe run oyun.uxb > cikti.txt
```

| Kanal | Taşıdığı içerik |
|---|---|
| Standart çıktı (stdout) | Program çıktısı ve bilgi iletileri |
| Standart hata (stderr) | Tanılar |
| Günlük dosyası | Kalıcı kayıt |

`--diag-format json` seçeneği, tanıları standart hata kanalına `uxb.diagnostics.v1` biçiminde yazar.

---

# Dördüncü Kısım — Hata Çözümleme

## 12. Hata kodları

Hata kodu, bir hatanın değişmeyen adıdır. İleti metni dile göre değişebilir, kod değişmez; bu nedenle arama yaparken, hata bildirirken ve betik yazarken kod kullanılır.

### 12.1 Kaynak

Kodlar ve iki dilli iletileri `i18n/hata_katalogu.csv` dosyasında tutulur:

```text
kod;sinif;en;tr
```

### 12.2 Kod aileleri

Kodlar iki düzeyde düşünülmelidir. **Genel sınıf kodları** (`E.xxxx`) hatanın derleyicinin hangi bölümünde oluştuğunu söyler. **Yapısal kodlar** ise hatanın kendisini adlandırır. Katalogda 25 genel sınıf ve 349 yapısal kod vardır.

```mermaid
pie showData
    title Yapısal hata kodlarının sınıflara dağılımı
    "Çalışma zamanı" : 91
    "Önişlemci" : 44
    "Tür denetimi" : 35
    "Anlam denetimi" : 26
    "Komut satırı" : 26
    "Ayrıştırıcı" : 23
    "x64 üretimi" : 22
    "Rapor yazma" : 10
    "Dış işlev çağrısı" : 9
    "Dosya içerme" : 9
    "Görev ve kilit" : 9
    "Diğer sınıflar" : 45
```

| Biçim | Anlamı |
|---|---|
| `E.xxxx` | Hatanın genel sınıfı |
| `UXB_<AŞAMA>_FAILED` | Aşamanın başarısız olduğunu bildiren genel kod; aşama adından türetilir ve katalogda ayrı satırı bulunmayabilir |
| `UXB_<KURAL>` | Belirli bir dil kuralının ihlali |
| `PREPROCESSOR_*` | Önişlemci yönergeleri |
| `LEX_*` | Sözcükleyici |
| `PARSER_*` | Ayrıştırıcı |
| `CLI_*` | Komut satırı |
| `RUNTIME_*` | Çalışma zamanı |
| `FFI_*` | Dış kitaplık çağrıları |

Aynı hata için birden çok kod kaydedildiğinde **en özel kod** esas alınır. Örneğin `E.0200` hatanın ayrıştırıcıda olduğunu, `PARSER_STMT_FAIL` ise bir deyimin çözümlenemediğini söyler.

**Kodun parçaları.** Yapısal kodlar büyük harfle yazılır ve parçaları alt çizgiyle ayrılır. Baştaki parça kaynağı, sondaki parçalar sorunu anlatır:

| Kod | Kaynak | Sorun |
|---|---|---|
| `UXB_ARRAY_BOUNDS` | uXBasic kuralı | Dizi sınırı |
| `PREPROCESSOR_TEMPLATE_UNDEFINED` | Önişlemci | Şablon tanımsız |
| `CLI_UNKNOWN_VERB` | Komut satırı | Bilinmeyen fiil |
| `LEX_INCLUDE_CYCLE` | Dosya içerme | Dosyalar birbirini içeriyor |

Bütün genel sınıflar Ek C'de, bütün yapısal kodlar Ek D'de açıklamalarıyla verilmiştir.

### 12.3 Genel sınıf numaraları

| Kod | Sınıf | Kod | Sınıf |
|---|---|---|---|
| `E.0001` | Genel | `E.0400` | MIR |
| `E.0010` | Komut satırı | `E.0410` | Yorumlayıcı |
| `E.0020` | Dil ve ileti | `E.0500` | Arka uç |
| `E.0030` | Dosya yolu | `E.0510` | x64 |
| `E.0040` | Rapor | `E.0530` | JavaScript |
| `E.0100` | Sözcükleyici | `E.0540` | WebAssembly metni |
| `E.0110` | Önişlemci | `E.0550` | Tarayıcı |
| `E.0120` | Dosya içerme | `E.0600` | Çalışma zamanı |
| `E.0200` | Ayrıştırıcı | `E.0610` | Dış işlev çağrısı |
| `E.0210` | Söz dizimi ağacı | `E.0620` | Büyük sayılar |
| `E.0300` | Anlam | `E.0700` | Test |
| `E.0310` | Tür | `E.0800` | Derleyici iç hatası |
| `E.0320` | Bellek yerleşimi | | |

`E.0001` bilgi kayıtlarında da kullanılır; hata olup olmadığı seviyeden anlaşılır.

---

## 13. Çıkış kodları

Çıkış kodu, derleyicinin işletim sistemine bildirdiği sonuçtur. PowerShell'de `$LASTEXITCODE` ile okunur.

Çıkış kodu tek bir sayıdır ve hatanın ayrıntısını taşımaz. Görevi, betiklerin başarı ile başarısızlığı ayırmasını ve hangi aşamada durulduğunu bilmesini sağlamaktır:

```powershell
bin\uxb.exe bld oyun.uxb
if ($LASTEXITCODE -ne 0) { "Derleme durdu. Kod: $LASTEXITCODE" }
```

| Kod | Anlamı |
|---:|---|
| 0 | Başarı |
| 1 | Ayrıştırma ya da anlam hatası |
| 2 | Yapılandırma, kaynak dosya, önişlemci ya da sözcükleyici hatası |
| 3–4 | Dış kod birlikte çalışma hatası |
| 5 | AST yorumlayıcı hatası |
| 6 | x64 assembly üretimi hatası |
| 7 | NASM ya da rapor yazma hatası |
| 8–10 | Ara rapor üretimi hatası |
| 11 | MIR kurma hatası |
| 12 | MIR iyileştirme hatası |
| 13 | MIR yorumlayıcı hatası |
| 14 | x64 derleme ya da AST raporu hatası |
| 15 | Koşu raporu yazılamadı |
| 16 | MIR raporu yazılamadı |
| 17 | AST sözleşme hatası |
| 18 | MIR doğrulama hatası |
| 19 | x64 üretim politikası hatası |
| 20 | Bilinmeyen ya da geçersiz komut satırı seçeneği |
| 21 | Genişletilmiş kayan nokta kitaplığı eksik |
| 22 | Çıktı ya da günlük yazılamadı |
| 23 | Web arka ucu hatası |
| 24 | Hizmet denetimi hatası |
| 25 | İki yorumlayıcının sonuçları farklı |
| 26 | x64 karşılaştırma hatası |
| 27 | Kapanış denetimi hatası |
| 28 | Tanı ya da kaynak eşleme denetimi hatası |
| 30 | Kaldırılmış ya da desteklenmeyen seçenek |

Bu tablo **derleyicinin** kodlarını açıklar. Derlenmiş `program.exe` ayrı bir süreçtir ve kendi çıkış kodunu verir; yakalanmamış bir çalışma hatasında bu kod 1'dir.

---

## 14. Bir hatanın kayıtlardaki görünümü

### 14.1 İzlenen örnek

Bir programın ikinci satırında kapanış ayracı eksiktir:

```text
a = (1 + 2
```

Açılan ayraç kapanmadan satır bitmiştir. Derleyici bu durumu satırın sonunda, kapanış ayracını beklediği yerde fark eder; bu yüzden bildirilen sütun açılış ayracını değil, eksikliğin anlaşıldığı noktayı gösterir.

Aynı olay farklı dosyalarda farklı ayrıntı düzeylerinde görünür:

```mermaid
flowchart TD
    H["2. satır, 11. sütun<br/>eksik kapanış ayracı"]
    H --> A["Çıkış kodu: 1"]
    H --> B["run_manifest.json<br/>aşama ve sonuç"]
    H --> C["all_diagnostics.json<br/>kod, ileti, konum"]
    H --> D["vscode_diagnostics.json<br/>düzenleyici konumu"]
    H --> E["kaynak_adı.hata.log<br/>zaman damgalı kayıt"]
    H --> F["layer_events.log<br/>duran aşama"]
    H --> G["parse_errors.txt<br/>numaralı liste"]
```

**`diagnostics/all_diagnostics.json`** — ayrıntı için esas kaynak:

```json
{
  "code": "PARSER_DIAGNOSTIC",
  "severity": "error",
  "layer": "parser",
  "phase": "parse",
  "occurrences": 1,
  "message_tr": "[PARSER_STMT_FAIL] [2:11] missing ) near EOL('') @2:11",
  "source": { "file": "<kaynak>", "line": 2, "col": 11, "length": 1, "known": true }
}
```

**`live/vscode_diagnostics.json`** — aynı konum, sıfırdan başlayan sayımla:

```json
{
  "code": "PARSER_DIAGNOSTIC",
  "range": { "start": { "line": 1, "character": 10 },
             "end":   { "line": 1, "character": 11 } }
}
```

**`logs/<kaynak_adı>.hata.log`**

```text
[<zaman>] [ERROR] [PARSER_DIAGNOSTIC] class=parser … source_line=2 source_col=11 …
[<zaman>] [HATA] [E.0200] class=Parser … msg=Sözdizimi (parser) hatası … raw=…
```

**`logs/layer_events.log`**

```text
BEGIN|PARSER|<kaynak>
DIAG|PARSER|UXB_PARSER_FAILED|parse failed with 1 error(s); first: …
END|PARSER|fail|parse failed with 1 error(s); first: …
```

İletinin parçaları şöyle okunur:

```text
[PARSER_STMT_FAIL]   [2:11]          missing )          near EOL
 özel hata kodu      satır:sütun     eksik olan öğe     satır sonunda
```

Beş kayıt birlikte okunduğunda tek bir olay ortaya çıkar. Çıkış kodu derlemenin durduğunu, künye durduğu aşamayı, tanı belgesi satırı ve sütunu, aşama günlüğü olayların sırasını, hata günlüğü ise zamanı verir. Beş ayrı hata yoktur.

### 14.2 Hata nesnesine dönüşen belgeler

Bir aşama başarısız olduğunda önceki ve sonraki katmanların tanı belgeleri de hata nesnesiyle yazılabilir:

```json
{
  "schema": "uxb.failure_diagnostic.v1.parser.lexer",
  "ok": false,
  "code": "UXB_PARSER_FAILED",
  "layer": "parser",
  "phase": "parser",
  "message": "parse failed with 1 error(s); …"
}
```

Bu içerik `lexer_diagnostics.json` dosyasında bulunsa da hata sözcükleyicide değildir. Şemanın sondan bir önceki parçası ve `layer` alanı **hatayı üreten aşamayı**, şemanın son parçası belgenin ait olduğu katmanı gösterir.

### 14.3 Konumu bilinmeyen hatalar

`source.known: false` ve `line: 0`, hatanın sıfırıncı satırda olduğunu değil, kesin konumun kaydedilmediğini belirtir. Konum çoğu kez iletinin içinde bulunur:

```text
YORDAM KonumBul(tanı)
    EĞER tanı.source.known İSE
        DÖNDÜR (tanı.source.line, tanı.source.col)

    EĞER tanı.message içinde "[line <s>:<k>]" VARSA   DÖNDÜR (s, k)
    EĞER tanı.message içinde "<dosya>.uxb:<s>" VARSA  DÖNDÜR (s, bilinmiyor)

    DÖNDÜR iletide geçen adın kaynaktaki yerleri
SON
```

### 14.4 Hata türlerine göre örnekler

Konumun her hata türünde aynı alanda bulunmaması, hata ararken en sık karşılaşılan güçlüktür. Aşağıdaki tablo denenmiş altı durumda konumun nerede bulunduğunu gösterir.

| Hata | Çıkış kodu | Kod | Konumun yeri |
|---|---:|---|---|
| Eksik ayraç | 1 | `PARSER_DIAGNOSTIC`, `PARSER_STMT_FAIL` | `source.line`, `source.col` |
| Sabite atama | 1 | `UXB_CONST_ASSIGNMENT` | İletideki addan aranır |
| Bulunmayan içerme dosyası | 2 | `UXB_PREPROCESSOR_FAILED`, `LEX_INCLUDE_FAILED` | İletideki `dosya:satır` |
| Kapanmamış metin | 2 | `LEX_UNTERMINATED_STRING` | `lineNo`, `colNo` |
| Yakalanmamış çalışma hatası | 5 (AST) | `UXB_AST_INTERPRETER_FAILED` | İletideki `[line s:k]` |
| Bilinmeyen seçenek | 20 | Komut satırı hatası | Komutun kendisi; yuva açılmaz |

---

## 15. Hata türüne göre başvuru sırası

Hata ararken bütün dosyaları okumak gerekmez. Önce koşunun açılıp açılmadığı, sonra sonucun ne olduğu, en son ayrıntı incelenir. Her adım bir sonraki dosyayı belirler.

### 15.1 Genel karar akışı

```mermaid
flowchart TD
    S["Beklenen sonuç alınamadı"] --> Q1{"Yuva açılmış mı?"}
    Q1 -->|"Hayır"| T["Terminal iletisi<br/>manual/logs"]
    Q1 -->|"Evet"| Q2{"run_manifest.status"}
    Q2 -->|"RUNNING"| L["layer_events.log<br/>son BEGIN"]
    Q2 -->|"FAIL"| E["error_summary.json<br/>first_error"]
    Q2 -->|"PASS"| Q3{"Sorun nerede?"}
    E --> D["all_diagnostics.json<br/>ileti ve konum"]
    Q3 -->|"EXE açılmıyor"| X["Bölüm 7.2"]
    Q3 -->|"Çıktı yanlış"| O["execution/<br/>ya da kaynak mantığı"]
    Q3 -->|"Web çıktısı eksik"| W["backend/hedef/report.json"]
```

### 15.2 Sistematik inceleme

```text
YORDAM HatayıBul(yuva)
    künye ← oku(yuva/json/run_manifest.json)
    DOĞRULA künye.source incelenen kaynak dosyadır
    DOĞRULA künye.run_id koşu defterindeki son satırla aynıdır

    özet ← oku(yuva/json/diagnostics/error_summary.json)
    EĞER özet.error_count + özet.fatal_count > 0
        ilk ← özet.first_error
        yaz(ilk.layer, ilk.code, ilk.message_tr)
        konum ← KonumBul(all_diagnostics içindeki ilk hata)
        DÖNDÜR konum

    EĞER künye.status = "RUNNING"
        DÖNDÜR layer_events.log içindeki bitişsiz son aşama

    DÖNDÜR "Derleme hatası yok; üretilen program incelenmeli"
SON
```

Yordam önce doğru koşuya bakıldığını doğrular. Bu adım atlanırsa başka bir programın ya da eski bir derlemenin hatası düzeltilmeye çalışılabilir.

Düzeltmeye **ilk hatadan** başlanır. Sonraki hatalar ilk hatanın sonucu olabilir.

Bir ayraç eksikliği, derleyicinin sonraki satırları da yanlış yorumlamasına yol açabilir. Bu durumda tek bir yazım hatası listede birkaç hata olarak görünür. İlk hata düzeltilip program yeniden derlendiğinde diğerleri çoğu kez kaybolur.

Aynı işlem, Bölüm 24'te anlatılan hata okuyucusuyla tek komutta yapılabilir:

```powershell
python tools\diagnostics\uxb_hata_oku.py yuva build\son
```

### 15.3 Başvuru tablosu

| Belirti | Birinci kaynak | İkinci kaynak |
|---|---|---|
| Söz dizimi hatası | `parse_errors.txt` | `all_diagnostics.json` |
| Tanımsız ad, tür uyuşmazlığı | `all_diagnostics.json` | `symbols.json`, `types.json` |
| İçerme ya da yönerge hatası | `all_diagnostics.json` | `preprocessed.uxb` |
| MIR doğrulama hatası | `mir_verify_semantic.json` | `semantic_mir.json` |
| NASM ya da bağlama hatası | `build_all.stderr.txt` | `program.asm`, `program_link_args.rsp` |
| Yorumlama sırasında hata | `*_exec_result.json` → `error_text` | `<kaynak_adı>.hata.log` |
| JavaScript ya da WebAssembly hatası | `backend/<hedef>/report.json` | `opcode_coverage.csv` |
| Derleme yavaş | `layer_timing.json` | `session_live.json` |
| Günlük hiç oluşmadı | Terminal iletisi, çıkış kodu | `manual/logs/uxbasic.hata.log` |

---

# Beşinci Kısım — Test Kanıtları ve Yönetim

## 16. Test kanıt klasörleri

Test kanıtı, belirli bir derleyicinin belirli testlerde gerçekten ne yaptığını gösteren kayıttır. Bu bölümdeki belgeleri `tests/turkce_ad/run_tests.py` koşucusu üretir. Çıktı klasörü `--output` seçeneğiyle belirlenir; seçenek verilmezse kayıtlar `reports` altına yazılır. `derleme.log` ise derleyici derleme betiğinin saklanan çıktısıdır.

Kanıt ile yargı ayrı şeylerdir. “Test geçti” bir yargıdır; hangi derleyicinin, hangi kaynağı, hangi komutla çalıştırdığı ve ekrana ne yazıldığı ise kanıttır. Kanıt saklandığında yargı sonradan denetlenebilir. Kanıt yoksa testin gerçekten çalıştığı da, beklentinin sonradan değiştirilip değiştirilmediği de anlaşılamaz.

Klasör yapısı dıştan içe doğru beş soruyu yanıtlar: Hangi derleyici denendi? Hangi konu sınandı? Hangi senaryo kullanıldı? Hangi motor çalıştı? Ne gözlendi?

### 16.1 Hiyerarşi

```text
<build_kimliği>/                    hangi derleyici
├── derleme.log                     derleyici nasıl üretildi
└── <test_grubu>/
    └── <test_paketi>/              hangi konu
        ├── run_identity.json       hangi ikili ve hangi beklentiler
        ├── summary.json            paketin toplu sonucu
        └── <test_adı>/             hangi senaryo
            └── <motor>/            hangi çalıştırma yolu
                └── result.json     gözlenen sonuç
```

| Motor klasörü | Çalıştırma yolu |
|---|---|
| `AST` | Söz dizimi ağacını doğrudan yorumlar |
| `MIR` | Ara gösterimi yorumlar |
| `x64` | MIR'den yerel program üretir ve çalıştırır |
| `AST-x64` | Söz dizimi ağacından yerel program üretir |
| `JS` | JavaScript üretir ve Node.js ile çalıştırır |
| `WASM` | WebAssembly üretir ve Node.js ile çalıştırır |

Aynı program bütün motorlarda aynı sonucu vermelidir. Birden çok motorun koşulmasının nedeni budur: sonuçlardan biri diğerlerinden ayrılıyorsa hata büyük olasılıkla o motorun yolundadır.

Her testte bütün motorların bulunması gerekmez. Motor listesi testin tanımından ya da koşu seçeneğinden gelir; bir motor klasörünün eksikliği, bu tanıma bakılmadan başarısızlık sayılmaz.

### 16.2 Derleyici günlüğü — `derleme.log`

```text
FBC_BUILD_START arch=x64 generator=<üretici> source=<ana kaynak>
FBC_BUILD_END arch=x64 exit=<kod> elapsed_seconds=<süre>
OK: x64 compiler=<üretilen derleyici>
COMPILER_ARCH=x64
```

Bu günlük, uXBasic programının değil derleyicinin üretilmesine aittir. Başlangıç satırı hangi kaynağın hangi kod üreticisiyle derlendiğini, bitiş satırı sonucu ve süreyi verir. `OK:` satırı üretilen `uxb.exe` dosyasının tam yolunu gösterir.

| İçerik | Yorumu |
|---|---|
| `exit=0` ve `OK:` satırı | Derleyici üretildi |
| `<dosya>(<satır>) error <n>: …` | Kaynakta hata var; derleyici üretilmedi |
| `<dosya>(<satır>) warning <n>…` | Uyarı; tek başına üretimi durdurmaz |

Başarısız bir derlemede satırlar şu düzende görülür:

```text
FBC_BUILD_START arch=x64 generator=gas64 source=<ana kaynak>
FBC_BUILD_END arch=x64 exit=1 elapsed_seconds=17.663
<dosya>.fbs(128) error 4: Duplicated definition, cls in '…'
<dosya>.fbs(129) error 17: Syntax error in '…'
```

Burada 128. satırdaki yinelenen tanım asıl nedendir; 129. satırdaki hata onun ardından oluşmuştur. FreeBASIC iletilerinde de düzeltmeye ilk hatadan başlanır.

Günlükte yalnız “error” sözcüğünü aramak yanıltıcıdır; sözcük değişken adlarında ve uyarı metinlerinde de geçebilir.

### 16.3 Koşu kimliği — `run_identity.json`

```json
{
  "compiler_sha256": "<derleyici özeti>",
  "cases_sha256": "<beklentilerin özeti>",
  "native_runtime_sha256": "<çalışma zamanı özeti>"
}
```

SHA-256, dosya içeriğinden hesaplanan parmak izidir; içerik değişirse özet de değişir. Dosyanın adı ya da tarihi özeti etkilemez. Bu sayede iki klasördeki farklı adlı derleyicilerin aynı dosya olup olmadığı kesin olarak anlaşılır. `native_runtime_sha256` yalnız ayrı bir çalışma zamanı seçildiğinde yazılır. Yarıda kalan bir koşu, ancak bu değerler aynıysa sürdürülür.

### 16.4 Paket özeti — `summary.json`

| Alan | Anlamı |
|---|---|
| `compiler`, `sha256` | Kullanılan derleyici ve özeti |
| `cases_sha256` | Test beklentilerinin özeti |
| `total`, `passed`, `failed` | Toplam, geçen ve düşen kontrol sayısı |
| `results` | Bütün test sonuçları |

`total`, test sayısını değil **test × motor** sayısını gösterir. Dört motorda koşan on test, kırk kontrol eder.

Özet dosyası yönlendirme amacıyla okunur. `failed` sıfırsa paketin bütün kontrolleri geçmiştir. Sıfırdan büyükse `results` içinde `passed` değeri `false` olan kayıtlar bulunur ve her birinin `case` ile `engine` alanları incelenecek klasörü verir.

### 16.5 Tek test sonucu — `result.json`

```json
{
  "case": "<test_adı>",
  "engine": "<motor>",
  "passed": true,
  "actual": "<gözlenen çıktı>",
  "steps": [
    { "command": ["<derleyici>", "…"], "exit": 0, "stdout": "…", "stderr": "" },
    { "command": ["<program>"],        "exit": 0, "stdout": "…", "stderr": "" }
  ],
  "file_checks": {},
  "source_sha256": "<özet>",
  "compiler_sha256": "<özet>",
  "artifact_sha256": {},
  "artifact_root": "<geçici klasör>",
  "evidence_root": "<bu kaydın klasörü>"
}
```

| Alan | Yorumu |
|---|---|
| `passed` | Testin sonucu |
| `actual` | Son adımın karşılaştırmaya hazırlanmış çıktısı |
| `steps` | Çalıştırılan komutlar; derleyen motorlarda ilk adım derleme, ikinci adım programdır |
| `file_checks` | Testin oluşturması beklenen dosyaların denetimi |
| `artifact_root` | Üretim klasörü; varsayılan kipte koşu sonunda silinir |
| `build_failure_files` | Yerel motor düştüğünde saklanan derleme dosyası parçaları |
| `reused_from_previous_attempt` | Sonucun önceki denemeden alındığı |

Belge yukarıdan aşağıya şöyle okunur: `case` ve `engine` hangi denemenin incelendiğini, `passed` sonucu, `steps` sonucun nasıl oluştuğunu gösterir. Derleyen motorlarda iki adım bulunur. Yalnız birinci adım varsa program derlenememiş, iki adım varsa program derlenmiş ve çalıştırılmıştır.

Özel çıkış değerleri: `-999` zaman aşımını, `-998` çalıştırılacak dosyanın bulunamadığını gösterir.

### 16.6 Beklenen sonuç

Beklenen değer `result.json` içinde değil, testin kaynağındadır: ya paketin `cases.json` dosyasında ya da `expected` klasöründe.

| Dosya | Görevi |
|---|---|
| `<ad>.txt` | Beklenen tam çıktı |
| `<ad>.contains.txt` | İletide geçmesi gereken metin; `<motor>=<metin>` ya da `ALL=<metin>` |
| `<ad>.rc.txt` | Beklenen çıkış kodu; test arayüzünün kullandığı ek ölçüt |
| `<ad>.engines.txt` | Testin geçerli olduğu motorlar |
| `<ad>.stdin.txt` | Programa verilecek girdi |
| `<ad>.files.json` | Beklenen dosyalar |

Beklenen değerin ayrı tutulması bilinçli bir seçimdir. Beklenti testin parçasıdır ve bütün derleyici sürümlerinde aynı kalmalıdır; gözlenen sonuç ise her koşuda yeniden oluşur.

Başarı koşulu testin türüne göre değişir:

```text
YORDAM TestGeçtiMi(test, sonuç)
    son ← sonuç.steps içindeki son adım

    EĞER test bir hata bekliyorsa                  # olumsuz test
        DÖNDÜR son.exit ∉ {0, −999, −998}
               VE beklenen_metin, sonuç.actual içinde geçiyor

    DÖNDÜR bütün adımların exit değeri = 0         # olumlu test
           VE sonuç.actual = beklenen_çıktı
           VE bütün dosya denetimleri başarılı
SON
```

Olumsuz testte sıfırdan farklı çıkış kodu beklenen davranıştır; bu nedenle `exit: 1` ile `passed: true` birlikte bulunabilir.

İki test türü bir örnekle karşılaştırılabilir:

| Özellik | Olumlu test | Olumsuz test |
|---|---|---|
| Amaç | Özelliğin doğru çalıştığını göstermek | Hatalı kullanımın doğru reddedildiğini göstermek |
| Örnek program | `PRINT 1 + 2` | Bir sabite değer atama |
| Beklenti | Çıktı `3`, çıkış kodu 0 | `UXB_CONST_ASSIGNMENT`, çıkış kodu sıfırdan farklı |
| Hatalı sayılacağı durum | Çıktının farklı olması | Programın hata vermeden derlenmesi |

### 16.7 Başarısız bir testin incelenmesi

```text
YORDAM DüşenleriSınıflandır(paket)
    özet ← oku(paket/summary.json)
    HER s İÇİN özet.results İÇİNDE passed = false OLANLAR
        ilk ← s.steps[0];  son ← s.steps içindeki son adım

        EĞER son.exit = −999          → "zaman aşımı"
        DEĞİLSE EĞER son.exit = −998  → "çalıştırılacak dosya üretilmedi"
        DEĞİLSE EĞER adım sayısı = 1  → "derleme ya da yorumlama sonucu beklenenden farklı"
        DEĞİLSE EĞER son.exit ≠ 0     → "program çalışırken hata verdi"
        DEĞİLSE                       → "çıktı ya da dosya beklenenden farklı"
SON
```

Bir düşüş her zaman derleyicinin hatalı olduğu anlamına gelmez. Zaman aşımı bilgisayarın o andaki yükünden, eksik dosya kurulum sorunundan, farklı çıktı ise yanlış yazılmış bir beklentiden kaynaklanabilir. Sınıflandırma bu olasılıkları ayırmak için yapılır.

Aynı testin motorlardaki sonuçları karşılaştırılarak olası kaynak daraltılır:

| Dağılım | Öncelikli inceleme alanı |
|---|---|
| Bütün motorlar düşüyor | Ön uç, anlam denetimi ya da testin beklentisi |
| MIR, x64, JS ve WASM düşüyor; AST geçiyor | MIR kurma aşaması |
| Yalnız x64 düşüyor | Assembly üretimi, bağlama ya da yerel çalışma zamanı |
| Yalnız JS düşüyor | JavaScript arka ucu |
| Yalnız WASM düşüyor | WebAssembly arka ucu |

Tablo kesin tanı değil, inceleme önceliği verir.

---

## 17. İki derleyici sürümünün karşılaştırılması

Derleyicideki her değişiklik bir sorunu çözerken başka bir davranışı bozabilir. Karşılaştırma, aynı testlerin iki sürümde koşulup sonuçların tek tek eşlenmesidir. Amaç yalnız yeni hataları bulmak değil, eski hatalardan hangilerinin gerçekten kapandığını da kanıtlamaktır.

```mermaid
flowchart LR
    T["Aynı testler<br/>aynı beklentiler"] --> E["Eski derleyici"]
    T --> Y["Yeni derleyici"]
    E --> ES["Eski summary.json"]
    Y --> YS["Yeni summary.json"]
    ES --> K["Test ve motor<br/>bazında eşleme"]
    YS --> K
    K --> G["Gerileme"]
    K --> D["Düzelme"]
    K --> S["Süren hata"]
```

### 17.1 Geçerlilik koşulu

İki sonuç, `cases_sha256` değerleri aynıysa doğrudan karşılaştırılabilir. Değer farklıysa testler ya da beklentiler de değişmiştir; bu durumda sonuç farkı yalnız derleyiciye bağlanamaz. Çalışma zamanı özetinin değişmesi de ayrıca değerlendirilir.

### 17.2 Sonuç sınıfları

| Eski | Yeni | Sınıf | Değerlendirme |
|---|---|---|---|
| Düştü | Geçti | Düzelme | Değişiklik amacına ulaşmış olabilir |
| Geçti | Düştü | Gerileme | Yeni sürüm yayımlanmadan incelenir |
| Geçti | Geçti | Süreklilik | Davranış korunmuştur |
| Düştü | Düştü | Süren hata | Önceden var olan kusurdur |
| Yok | Var | Yeni kapsam | Karşılaştırma tabanı yoktur |
| Var | Yok | Kapsam kaybı | Testin neden koşmadığı araştırılır |

```text
YORDAM Karşılaştır(eski, yeni)
    EĞER eski.cases_sha256 ≠ yeni.cases_sha256
        uyar("Beklentiler değişmiş")

    HER anahtar İÇİN birleşim(eski, yeni) anahtarları      # (test, motor)
        sınıf ← tabloya_göre(eski[anahtar].passed, yeni[anahtar].passed)
        ekle(rapor[sınıf], anahtar)

    DÖNDÜR rapor
SON
```

Yalnız toplam sayılar karşılaştırılmaz. Bir hata düzelirken başka bir test bozulursa toplam değişmez, fakat gerileme oluşmuştur.

### 17.3 Örnek değerlendirme

Aşağıdaki tablo dört kontrolün iki sürümdeki sonucunu gösterir:

| Test | Motor | Eski | Yeni | Sınıf |
|---|---|---|---|---|
| `dizi_siniri` | MIR | Geçti | Geçti | Süreklilik |
| `dizi_siniri` | x64 | Düştü | Geçti | Düzelme |
| `metin_kesme` | JS | Geçti | Düştü | Gerileme |
| `buyuk_sayi` | WASM | Düştü | Düştü | Süren hata |

Her iki sürümde de iki kontrol düşmüştür. Toplamlara bakan biri hiçbir şeyin değişmediği sonucuna varır. Oysa bir hata kapanmış, daha önce çalışan bir davranış bozulmuştur. Yeni sürümle ilgili karar, `metin_kesme` testinin JavaScript yolundaki nedenine göre verilir.

### 17.4 Karar ölçütleri

| Durum | Uygun karar |
|---|---|
| Gerileme yok, hedeflenen düzelme var | Yeni sürüm kabul edilebilir |
| Gerileme yok, hedeflenen düzelme de yok | Değişiklik amacına ulaşmamıştır |
| Gerileme var | Neden bulunana kadar eski sürüm korunur |
| Beklentiler değişmiş | İki derleyici aynı beklentilerle yeniden koşulur |
| Yalnız zaman aşımları farklı | Test daha düşük yük altında yinelenir |
| Kapsam kaybı var | Koşmayan testler geçmiş sayılmaz |

---

## 18. Saklama, taşıma ve gizlilik

`build` klasörü zamanla büyür. Yerel program derlemeleri DLL kopyaları taşıdığı için birkaç kilobaytlık bir program bile birkaç megabaytlık bir paket oluşturur. Büyümeyi denetlemenin yolu her şeyi silmek değil, içeriğin yeniden üretilip üretilemeyeceğini ayırmaktır.

### 18.1 Saklama ölçütleri

| Öğe | Yeniden üretilebilir mi? | Yaklaşım |
|---|---|---|
| Çalışma yuvaları | Evet, kaynak ve derleyici varsa | Sonraki koşu yeniler |
| `compiler`, `runtime` | Evet, araç zinciri varsa | Kullanımda olduğundan korunur |
| `scratch` | Genellikle | Sahibi gerek kalmadığını doğrular |
| Test kanıtı | Aynı sonuç ancak aynı ikiliyle | Karar dayanağı olduğu sürece saklanır |
| Eski ikili arşivi | Her zaman değil | Karşılaştırma gereksinimine göre saklanır |

Bir alan kaldırılmadan önce, onu kullanan süreç, betik ve ortam değişkeni bulunmadığı doğrulanır. `UXB_NATIVE_RUNTIME_DIR` ile gösterilen bir `runtime` alt klasörünün kaldırılması, sonraki derlemeleri bozar.

```text
YORDAM KaldırılabilirMi(klasör)
    EĞER klasör compiler ya da kullanılan runtime İSE     DÖNDÜR hayır
    EĞER klasörü kullanan çalışan bir süreç VARSA         DÖNDÜR hayır
    EĞER klasör bir kararın tek kanıtıysa                 DÖNDÜR hayır
    EĞER içerik kaynak ve araçlarla yeniden üretilebiliyorsa
        DÖNDÜR evet, sahibinin onayıyla
    DÖNDÜR belirsiz; korunmalı
SON
```

Klasör boyutları şu komutla görülebilir; komut hiçbir şeyi değiştirmez:

```powershell
Get-ChildItem build -Directory | ForEach-Object { [pscustomobject]@{ Klasor = $_.Name; MB = [math]::Round((Get-ChildItem $_ -Recurse -File | Measure-Object Length -Sum).Sum / 1MB, 1) } } | Sort-Object MB -Descending
```

### 18.2 Taşıma

- Yerel program DLL'leriyle, web programı çalışma zamanı dosyalarıyla taşınır.
- JSON ve günlüklerdeki yollar üretildikleri bilgisayara aittir; klasör taşındığında güncellenmez.
- Üretilen `.bat` dosyaları yerel araç yollarına bağlı olabilir; başka bilgisayarda derleme yinelenir.

### 18.3 Gizlilik

Belgelerde ve günlüklerde şu bilgiler bulunabilir:

Çıktılar geliştirme için ayrıntılıdır ve kişisel bilgi içerebilir. Klasör yolu çoğu bilgisayarda kullanıcının adını taşır; koşu defteri verilen komutları olduğu gibi saklar. Komut satırına parola ya da erişim anahtarı yazılmışsa o da kayda geçer.

| Bilgi | Bulunduğu yer |
|---|---|
| Kullanıcı ve klasör adları | Neredeyse bütün yollar |
| Komut satırları | `calisma_gunlugu.tsv`, `result.json` |
| Kaynak kodun kendisi | `original_source.uxb`, `preprocessed.uxb`, `tokens.json`, `ast.json` |
| Program çıktısı | `execution/*`, `result.json` |

Bir yuva ya da test kanıtı paylaşılmadan önce bu alanlar gözden geçirilir. Hata bildirimi için çoğunlukla şu dört dosya yeterlidir: `run_manifest.json`, `all_diagnostics.json`, `<kaynak_adı>.hata.log` ve `layer_events.log`.

---

# Altıncı Kısım — Araçlar ve Betikler

## 19. Araçların sınıflandırılması

Proje klasöründe çok sayıda betik vardır. Hepsi aynı işi yapmaz: bir bölümü derleyiciyi, bir bölümü uXBasic programlarını, bir bölümü DLL dosyalarını derler; kalanları sınar, karşılaştırır ya da denetler. Doğru aracı seçmek için önce **neyin üretileceği** belirlenir.

```mermaid
flowchart TD
    Q{"Yapılacak iş"} -->|"uXBasic programımı çalıştırmak"| A["uxb run"]
    Q -->|"Programımdan EXE üretmek"| B["uxb bld"]
    Q -->|"Programımdan web çıktısı üretmek"| C["uxb jsw, uxb wat"]
    Q -->|"Derleyiciyi yeniden üretmek"| D["build_64.ps1"]
    Q -->|"Çalışma zamanını üretmek"| E["build_runtime_dll.ps1"]
    Q -->|"C kitaplığını DLL yapmak"| F["build_ad_dll.bat"]
    Q -->|"Motorları karşılaştırmak"| G["uxb_test_arayuzu.py"]
    Q -->|"Hatayı anlamak"| H["uxb_hata_oku.py"]
```

### 19.1 Araç dizini

| Araç | Sınıf | Girdi | Çıktı |
|---|---|---|---|
| `bin/uxb.exe` | Program derleme | `.uxb`, `.bas` | EXE, JS, WAT, tanılar |
| `build_64.ps1` | Derleyici derleme | `src/` | `bin/uxb.exe` |
| `compiler/scripts/build_uxb_main_64.ps1` | Derleyici derleme | `src/` | `uxb.exe`, künye, günlük |
| `tools/claude/uxb_build.ps1` | Derleyici derleme | `src/` | `bin/uxb_<ad>.exe` |
| `native/uxb_runtime/build_runtime_dll.ps1` | DLL derleme | C++ kaynakları | `uxb_runtime.dll` |
| `runtime_ext/<ad>/build_<ad>_dll.bat` | DLL derleme | C ya da C++ kaynağı | `<ad>.dll` |
| `tools/library_tools/uxb_library_build.py` | DLL derleme | Kitaplık bildirimi | Kitaplık kümesi, özet |
| `tools/uxbdll/uxbdll.py` | DLL derleme | Derlenmiş uXBasic modülü | DLL, sarmalayıcı |
| `01_Build_X64_Exe_One.ps1` | Program derleme | Tek `.uxb` | EXE, `summary.json` |
| `02_Build_Web_WAT_WASM_JS_One.ps1` | Program derleme | Tek `.uxb` | Web paketi, `summary.json` |
| `tools/claude/uxb_run3.ps1` | Karşılaştırma | Tek `.uxb` | Motor çıktıları |
| `tools/test_arayuzu/uxb_test_arayuzu.py` | Test, karşılaştırma | Program ya da paket | Sonuç çizelgesi |
| `tests/uxb_test.ps1` | Test | Test paketleri | Rapor, günlükler |
| `tests/turkce_ad/run_tests.py` | Test | Test paketi | Kanıt klasörü (Bölüm 16) |
| `tools/library_tools/uxb_library_export_audit.py` | Denetim | DLL dosyaları | Eksik işlev raporu |
| `tools/uxb_arac_bul.ps1` | Kurulum | Bilgisayardaki araçlar | `config/uxb_araclar.json` |
| `tools/maintenance/uxb_hata_kodlari.py` | Denetim | `src/`, hata kataloğu | Eksik kod raporu |
| `tools/diagnostics/uxb_hata_oku.py` | Hata okuma | Yuva ya da test kanıtı | Açıklama |

### 19.2 Dış araçların bulunması

uXBasic; NASM, gcc ve wat2wasm gibi dış programlardan yararlanır. Yerleri `config/uxb_araclar.json` dosyasında tutulur. Kurulum şu komutla denetlenir:

```powershell
pwsh -NoProfile -File tools\uxb_arac_bul.ps1 -Denetle
```

Çıktının her satırı bir aracı, durumunu ve yolunu gösterir:

```text
nasm      TAMAM           <yol>\nasm.exe
gcc       TAMAM           <yol>\gcc.exe
wat2wasm  TAMAM           <yol>\wat2wasm.exe
fbc64     TAMAM           <yol>\fbc64.exe
```

| Araç | Ne için gerekir |
|---|---|
| `fbc64` | Yalnız derleyicinin kendisini derlemek |
| `nasm` | `uxb bld`; assembly metnini nesne dosyasına çevirmek |
| `gcc`, `g++` | `uxb bld` bağlaması; DLL derlemek |
| `wat2wasm` | WebAssembly ikilisi üretmek |
| `node` | JavaScript ve WebAssembly çıktısını komut satırında çalıştırmak |
| `python` | Test, denetim ve hata okuma araçları |

Seçenekler: `-Denetle` durumu gösterir, `-Derin` disklerde daha geniş arama yapar, `-PathEkle` `uxb` komutunu her klasörden kullanılabilir duruma getirir, `-DllTopla` derleyicinin gereksindiği DLL'leri bir araya getirir.

---

## 20. Derleyiciyi derleyen araçlar

Bu bölüm `uxb.exe` dosyasının üretilmesini anlatır. Yalnız uXBasic programı yazan bir kullanıcının bu araçlara gereksinimi yoktur; hazır `bin/uxb.exe` yeterlidir.

### 20.1 `build_64.ps1`

Derleyiciyi üreten ana giriştir. Bütün işi `compiler/scripts/build_uxb_main_64.ps1` betiğine aktarır.

```powershell
pwsh -NoProfile -File build_64.ps1 -Release
```

| Seçenek | Etkisi |
|---|---|
| `-Release` | En iyileştirilmiş derleme; seçenek verilmezse de bu kip kullanılır |
| `-Debug` | Hata ayıklama bilgisi ve ek çalışma denetimleri (`-exx`, `-g`) |
| `-Force` | Kaynak değişmemiş olsa da yeniden derler |
| `-OutputPath <exe>` | Ana derleyici yerine proje içindeki başka bir dosyaya yazar |
| `-StageRuntimeOnly` | Derlemez; özel derleyicinin yanına gerekli DLL'leri koyar |
| `-HostLibraries` | Özel derleyicinin yanına konacak ek kitaplıklar |

`-OutputPath` verilmediğinde hedef `bin/uxb.exe` dosyasıdır ve eski dosyanın yerini alır. Deneme derlemelerinde ayrı bir yol gösterilir:

```powershell
pwsh -NoProfile -File build_64.ps1 -OutputPath build\compilers\deneme\uxb.exe
```

**Betiğin çalışması**

```text
YORDAM DerleyiciyiDerle(seçenekler)
    kök ← src/main.bas ve compiler klasörünü içeren üst klasör
    DOĞRULA gömülü JavaScript ve WebAssembly çalışma zamanları kaynaklarıyla aynıdır
    DOĞRULA fbc64.exe vardır

    EĞER -Force YOKSA VE uxb.exe bütün kaynaklardan yeniyse
        yaz("COMPILER_UP_TO_DATE");  BİTİR 0

    ÇALIŞTIR fbc64 -lang fb -gen gas64 -w all -t 65536 [-O 2 -strip | -g] src/wrappers/uxb_main_wrapper.bas
    günlüğe yaz: araç, kaynak, seçenekler, süre, çıkış kodu
    DOĞRULA çıktı vardır, çıkış kodu 0'dır, dosya x64 mimarisindedir
    DOĞRULA hedef uxb.exe o anda çalışmıyor

    geçici dosyayı uxb.exe adına taşı
    compiler_hosts.json yaz
    yaz("OK: x64 compiler=…")
SON
```

Betik yeni dosyayı önce geçici bir adla üretir ve ancak denetimler geçince yerine koyar. Derleme başarısız olursa önceki `uxb.exe` bozulmaz.

| Çıktı | Yeri |
|---|---|
| Derleyici | `bin/uxb.exe` ya da `-OutputPath` |
| Künye | `build/compiler/compiler_hosts.json` |
| Günlük | `reports/libraries/logs/compiler_x64_fbc.log`; özel yolda `<hedef klasör>/logs/` |

### 20.2 `tools/claude/uxb_build.ps1`

Deneme derleyicileri üretir. Ana derleyicinin adını hedef olarak kabul etmez, böylece kullanılan `uxb.exe` yanlışlıkla ezilmez.

```powershell
pwsh -NoProfile -File tools\claude\uxb_build.ps1 -Name deneme1 -Tut 0
```

| Seçenek | Etkisi |
|---|---|
| `-Name` | Çıktı `bin/uxb_<ad>.exe` olur |
| `-SourceRoot` | Kaynağı başka bir kopyadan alır |
| `-Tut <n>` | Başarılı derlemeden sonra belirli adlı aday derleyicilerin en yeni `n` tanesini bırakır, **diğerlerini kalıcı olarak siler**; varsayılan 3, `0` ayıklamayı kapatır |

| Özel çıkış kodu | Anlamı |
|---:|---|
| 97 | Aynı hedefe başka bir derleme sürüyor |
| 98 | Hedef dosya o anda çalışıyor |
| 99 | Ana derleyicinin adı verildi |

### 20.3 Derleyici derleme hatasının okunması

FreeBASIC iletileri uXBasic hata kodlarını kullanmaz:

```text
<dosya>.fbs(128) error 4: Duplicated definition, cls in 'Dim cls As String = …'
      │      │        │        │                        │
      │      │        │        │                        └─ sorunlu metin
      │      │        │        └─ açıklama: yinelenen tanım
      │      │        └─ FreeBASIC hata numarası
      │      └─ satır
      └─ derleyicinin kaynak dosyası
```

| FreeBASIC iletisi | Anlamı |
|---|---|
| `error 4: Duplicated definition` | Aynı ad aynı kapsamda ikinci kez tanımlanmış |
| `error 17: Syntax error` | Yazım hatası |
| `error 24: Invalid data types` | İşlemde uyumsuz türler |

---

## 21. uXBasic programı derleyen araçlar

### 21.1 `uxb.exe` komutları

uXBasic programları `uxb.exe` ile işlenir. Komutun genel biçimi `uxb <fiil> <kaynak> [seçenekler]` şeklindedir.

| Fiil | İş | Ürün |
|---|---|---|
| `run` | Programı yorumlayıcıda çalıştırır | Ekran çıktısı, `execution/` |
| `bld` | Yerel program üretir | `program.exe` |
| `asm` | x64 assembly üretir | `.asm` |
| `js`, `jsw` | JavaScript üretir | `.js` |
| `wat`, `wasm` | WebAssembly üretir | `.wat`, `.wasm` |
| `web` | Tarayıcı çıktısı üretir | Web paketi |
| `cmp` | Yorumlayıcıları karşılaştırır | `interpreter_compare.json` |
| `pp`, `lex`, `par`, `ast`, `sem`, `mir` | İlgili aşamayı inceler | Aşama belgeleri |
| `chk` | Kaynağı denetler | Tanılar |
| `hlp`, `ver` | Yardım ve sürüm | Terminal iletisi |

Sık kullanılan seçenekler:

| Seçenek | Etkisi |
|---|---|
| `-e ast`, `-e mir` | Yorumlayıcıyı seçer |
| `-o <yol>` | Ana ürünün yolunu belirler |
| `--out-root <klasör>` | Çıktı kökünü değiştirir |
| `--run-id <ad>` | Yuvaya sabit ad verir |
| `--stop-after <aşama>` | Belirtilen aşamadan sonra durur |
| `--diag-format json` | Tanıları JSON olarak yazar |
| `--error-limit <n>` | Toplanacak hata sayısını sınırlar |
| `--message-lang tr`, `en` | İleti dilini seçer |
| `--max-steps <n>` | Yorumlayıcının adım sayısını sınırlar |

### 21.2 `.uxb` ve `.bas` uzantıları

`uxb.exe` iki uzantıyı da kabul eder ve ikisini de uXBasic programı olarak okur:

```powershell
bin\uxb.exe run oyun.uxb
bin\uxb.exe run oyun.bas
```

Aynı içerik iki uzantıyla da aynı sonucu verir. Uzantının denetlenmesi istenirse `--source-kind uxb` ya da `--source-kind bas` kullanılır; uyuşmazlıkta `CLI_SOURCE_KIND_MISMATCH` hatası verilir. FreeBASIC için yazılmış bir `.bas` dosyası uXBasic kurallarına uymuyorsa derlenmez; uzantının aynı olması dillerin aynı olduğu anlamına gelmez.

### 21.3 Derleyip çalıştıran örnek betik

Aşağıdaki betik programı ayrı bir yuvaya derler, başarılıysa çalıştırır, başarısızsa hata okuyucuyu çağırır:

```powershell
# Bir uXBasic programını derler; başarılıysa çalıştırır, başarısızsa hatayı açıklar.
param(
    [Parameter(Mandatory)][string]$Program,
    [string]$Uxb   = 'bin\uxb.exe',
    [string]$Cikti = 'build\ornek'
)
$kimlik = 'kosu_' + (Get-Date -Format 'yyyyMMdd_HHmmss')

& $Uxb bld $Program --out-root $Cikti --run-id $kimlik
$kod  = $LASTEXITCODE
$yuva = Join-Path $Cikti $kimlik

if ($kod -ne 0) {
    Write-Host "Derleme başarısız. Çıkış kodu: $kod"
    if (Test-Path $yuva) { python tools\diagnostics\uxb_hata_oku.py yuva $yuva }
    else                 { python tools\diagnostics\uxb_hata_oku.py kod $kod }
    exit $kod
}

$exe = Join-Path $yuva 'exe\x64_build\program.exe'
& $exe
Write-Host "Program çıkış kodu: $LASTEXITCODE"
exit $LASTEXITCODE
```

`derle_ve_calistir.ps1` adıyla proje köküne kaydedildiğinde şöyle kullanılır:

```powershell
pwsh -NoProfile -File derle_ve_calistir.ps1 -Program oyun.uxb
```

### 21.4 Tek komutla paket üreten betikler

**`01_Build_X64_Exe_One.ps1`** tek bir programı yerel uygulamaya dönüştürür:

```powershell
pwsh -NoProfile -File 01_Build_X64_Exe_One.ps1 -Source oyun.uxb -X64Mode MIR -RunExe
```

`-X64Mode` verilmezse eski AST yolu seçilir; güncel yol için `MIR` yazılır. `-RunExe` üretilen programı da çalıştırır. Çıktı klasörü `-OutRoot` ile belirlenir; verilmezse `products/release_runner` kullanılır.

**`02_Build_Web_WAT_WASM_JS_One.ps1`** aynı programdan bir web klasörü üretir:

```powershell
pwsh -NoProfile -File 02_Build_Web_WAT_WASM_JS_One.ps1 -Source oyun.uxb -OutRoot build\web_ornek
```

`browser` klasöründe `index.html`, `program.js`, `program.wat`, `program.wasm`, `manifest.json` ve çalışma zamanı dosyaları oluşur. `-OpenBrowser` yerel bir sunucu başlatıp sayfayı açar.

İki betik de sonunda bir `summary.json` yazar. Bu dosya test paketi özetiyle aynı adı taşır, fakat içeriği farklıdır:

| Alan | Anlamı |
|---|---|
| `schema` | `uxb-x64-one-summary-1` ya da `uxb-web-one-summary-1` |
| `status`, `rc` | Sonuç ve çıkış kodu |
| `exe`, `exe_exists` | Beklenen program yolu ve dosyanın varlığı |
| `run` | Program çalıştırıldıysa çıkış kodu ve çıktı dosyaları |

---

## 22. DLL derleyen araçlar

DLL, başka programların çalışırken yüklediği kitaplıktır. Projede üç ayrı DLL türü vardır ve her birinin aracı farklıdır.

| Tür | Kaynak dili | Araç | Örnek ürün |
|---|---|---|---|
| Çalışma zamanı | C++ | `build_runtime_dll.ps1` | `uxb_runtime.dll` |
| Eklenti kitaplığı | C, C++ | `runtime_ext/<ad>/build_<ad>_dll.bat` | `uxmath.dll` |
| uXBasic modülü | uXBasic | `uxb bld` ve `uxbdll.py` | Kullanıcının DLL'i |

```mermaid
flowchart LR
    C1["C++ kaynağı<br/>native/uxb_runtime"] -->|"g++"| R["uxb_runtime.dll"]
    C2["C kaynağı<br/>runtime_ext"] -->|"gcc"| E["eklenti DLL"]
    U["uXBasic modülü"] -->|"uxb bld"| O["program.asm"]
    O -->|"uxbdll ve gcc"| M["modül DLL"]
    R --> P["uXBasic programı"]
    E -->|"CALL DLL"| P
    M -->|"CALL DLL"| P
```

### 22.1 Çalışma zamanı: `build_runtime_dll.ps1`

```powershell
pwsh -NoProfile -File native\uxb_runtime\build_runtime_dll.ps1 -Variant auto -OutputDirectory build\runtime\deneme -SkipPublish
```

| `-Variant` | İçerik |
|---|---|
| `auto` | Bilgisayarda bulunan kitaplıkları kullanır |
| `std` | Yalnız standart C++ |
| `libuv` | libuv desteği zorunlu |
| `tbb` | oneTBB desteği zorunlu |
| `full` | İkisi de zorunlu |

```text
YORDAM ÇalışmaZamanınıDerle(çeşit)
    g++ derleyicisini bul
    libuv ve oneTBB dosyalarını ara
    EĞER çeşit bunları zorunlu kılıyorsa VE bulunamadıysa  HATA

    ÇALIŞTIR g++ -std=gnu++17 -O2 -Wall -Wextra -Werror -shared <kaynaklar>
    DOĞRULA DLL oluştu ve x64 mimarisindedir

    EĞER -SkipPublish VARSA
        bağımlı DLL'leri yanına kopyala
    DEĞİLSE
        DLL'i bin, build/compiler ve dist klasörlerine yayımla
    build_result.json yaz
SON
```

`-Werror` nedeniyle tek bir derleyici uyarısı bile üretimi durdurur. Yayımlama, açık programların kullandığı DLL'i değiştireceğinden denemelerde `-SkipPublish` kullanılır. Denenen DLL şöyle seçilir:

```powershell
$env:UXB_NATIVE_RUNTIME_DIR = "$PWD\build\runtime\deneme"
```

### 22.2 Eklenti kitaplıkları: `build_<ad>_dll.bat`

`runtime_ext` altındaki her kitaplığın kendi betiği vardır. Betikler aynı düzeni izler:

```text
YORDAM EklentiDerle(ad)
    gcc ← UXB_GCC ortam değişkeni YOKSA bilinen kurulum yolu
    DOĞRULA gcc ve kaynak dosya vardır
    ÇALIŞTIR gcc -O2 -Wall -Wextra -shared <kaynak> → dist/libraries/bin/<ad>.dll
    çıktıyı reports/libraries/logs/<ad>_gcc.log dosyasına yaz
    EĞER hata VARSA  günlüğü ekrana yaz;  BİTİR 1
    DLL'i bin klasörüne kopyala
SON
```

| Çıkış kodu | Anlamı |
|---:|---|
| 0 | DLL üretildi ve kopyalandı |
| 1 | gcc hatası; günlük incelenir |
| 2 | gcc bulunamadı |
| 3 | Kaynak dosya bulunamadı |

Kod tablosu `build_uxmath_dll.bat` betiğine göredir; diğer kitaplıkların betiklerinde ek adımlar bulunabilir.

### 22.3 Toplu derleme: `uxb_library_build.py`

`manifests/uxb_library_system.json` bildirimindeki kitaplıkları sırayla derler, mimarilerini denetler ve dağıtım klasörlerine yerleştirir.

```powershell
python tools\library_tools\uxb_library_build.py --set core
python tools\library_tools\uxb_library_build.py --library uxmath
```

| Seçenek | Etkisi |
|---|---|
| `--set minimal` | Yalnız zorunlu kitaplıklar |
| `--set core` | Zorunlu, çekirdek ve köprü kitaplıkları |
| `--set all` | Bildirimdeki bütün kitaplıklar |
| `--library <ad>` | Yalnız adı verilen kitaplık; yinelenebilir |
| `--audit-only` | Derlemeden denetim |
| `--fetch-deps` | Dış bağımlılıkları hazırlama |
| `--strict-all` | İsteğe bağlı kitaplık hatalarını da başarısızlık sayma |

Araç, eski bir DLL'in yeni sanılmaması için derlemeden önce ara çıktıları kaldırır; `bin` klasöründeki son çalışan kopyayı korur. Sonuç `library_build_summary.json` dosyasında özetlenir.

### 22.4 C ile DLL yazıp uXBasic'ten çağırma

En kısa tam örnek iki dosyadan oluşur. **`ornek.c`:**

```c
#include <stdint.h>

__declspec(dllexport) int32_t ornek_topla(int32_t a, int32_t b) {
    return a + b;
}

__declspec(dllexport) double ornek_ortalama(double a, double b) {
    return (a + b) / 2.0;
}
```

**`ornek.uxb`:**

```basic
DIM t AS I32
DIM o AS F64
t = CALL(DLL, "ornek.dll", "ornek_topla", I32, CDECL, "I32,I32", 40, 2)
o = CALL(DLL, "ornek.dll", "ornek_ortalama", F64, CDECL, "F64,F64", 1.0, 2.0)
PRINT "toplam="; t
PRINT "ortalama="; o
```

Derleme ve çalıştırma:

```powershell
gcc -std=c11 -O2 -Wall -Wextra -shared -static-libgcc -o ornek.dll ornek.c
```

```powershell
bin\uxb.exe run ornek.uxb
```

Çıktı AST yorumlayıcısında, MIR yorumlayıcısında ve `program.exe` olarak aynıdır:

```text
toplam=42
ortalama=1.5
```

`CALL(DLL, …)` bağımsız değişkenlerinin sırası:

| Sıra | Örnek | Anlamı |
|---|---|---|
| 1 | `DLL` | Çağrının türü |
| 2 | `"ornek.dll"` | Kitaplık dosyası |
| 3 | `"ornek_topla"` | İşlev adı |
| 4 | `I32` | Dönüş türü |
| 5 | `CDECL` | Çağrı kuralı |
| 6 | `"I32,I32"` | Bağımsız değişken türleri |
| 7 ve sonrası | `40, 2` | Değerler |

Yerel programda `ornek.dll`, `program.exe` dosyasının yanında bulunmalıdır. AST yorumlayıcısı, izin listesinde olmayan DLL için `FFI … deny-not-allowlisted` uyarısı yazabilir; uyarıdaki `mode=REPORT_ONLY` çağrının engellenmediğini, yalnız kaydedildiğini gösterir.

### 22.5 uXBasic kodundan DLL üretme: `uxbdll.py`

`uxbdll`, `uxb bld` ile derlenmiş bir modülün seçilen işlevlerini DLL olarak dışa açar. Hangi işlevlerin açılacağı bir JSON bildirimiyle belirtilir:

| Bildirim alanı | Anlamı |
|---|---|
| `build_dir` | `uxb bld` çıktısının klasörü |
| `output_dir`, `dll_name` | Üretilecek DLL'in yeri ve adı |
| `namespace`, `wrapper_bas` | Üretilecek uXBasic sarmalayıcısı |
| `exports[].public` | DLL'in dışarıya gösterdiği ad |
| `exports[].internal` | Assembly'deki etiket; `uxb_fn_<AD>` biçimindedir |
| `exports[].return`, `args` | Dönüş ve bağımsız değişken türleri |

Her iki yöntemde de önce modül derlenir:

```powershell
bin\uxb.exe bld modul.uxb --x64-mode MIR --build-x64-out build\modul_x64
```

Bundan sonra DLL iki yoldan üretilebilir:

| Özellik | Birinci yöntem: tek komut | İkinci yöntem: adım adım |
|---|---|---|
| Kullanım | `uxbdll.py --run` | `uxbdll.py`, `build_program.bat`, `gcc` |
| Bağlamayı başlatan | Üretilen `build_dll.bat` | Kullanıcı |
| Bağlamanın çalışma klasörü | Proje kökü | Derleme klasörü |
| Dışa aktarma denetimi | Kendiliğinden yapılır | `--verify-only` ile ayrıca yapılır |
| Uygun olduğu durum | Yinelenen, otomatik üretim | Her adımı görmek ve bağlama ayarlarını seçmek |

**Birinci yöntem: tek komut**

```powershell
python tools\uxbdll\uxbdll.py --manifest modul.uxdll.json --force --run
```

Araç bütün işi sırayla yürütür:

```text
YORDAM uxbdll_run(bildirim)
    DOĞRULA derleme klasöründeki dosyalar ve seçilen etiketler vardır
    seçilen etiketleri assembly'de genel yap
    yaz: modul.def, build_dll.bat, sarmalayıcı
    ÇALIŞTIR build_dll.bat
        EĞER bildirimde build_program doğruysa  build_program.bat çalıştır
        toolchain.env.bat dosyasını yükle
        bağlayıcı: program_link_args.rsp + modul.def → output_dir/modul.dll
        runtime_dependencies içindeki DLL'leri output_dir klasörüne kopyala
    DOĞRULA DLL bildirimdeki bütün işlevleri dışa aktarıyor
SON
```

Seçilen etiketler assembly'ye sonradan eklendiği için bildirimde `build_program` değeri `true` olmalıdır; böylece nesne dosyası yenilenir. İş başarıyla bittiğinde `PASS DLL build and export audit` satırı yazılır. `--run` yalnız Windows'ta çalışır.

**İkinci yöntem: adım adım**

Önce dışa aktarma listesi ve sarmalayıcı yazılır, seçilen etiketler genel yapılır:

```powershell
python tools\uxbdll\uxbdll.py --manifest modul.uxdll.json --force
```

Değişen assembly yeniden nesneye çevrilir:

```powershell
cmd /c build\modul_x64\build_program.bat
```

DLL, derleme klasörünün içinde bağlanır; `program_link_args.rsp` nesne dosyasını bu klasöre göre gösterir:

```powershell
Push-Location build\modul_x64; gcc -shared "@program_link_args.rsp" modul.def "-Wl,--enable-auto-import" -o modul.dll; Pop-Location
```

Üretilen DLL `output_dir` klasörüne kopyalandıktan sonra denetlenir:

```powershell
python tools\uxbdll\uxbdll.py --manifest modul.uxdll.json --verify-only
```

Denetim başarılıysa `PASS uxbdll export audit` satırı yazılır.

DLL'e sınıf değil düz işlevler açılır. Nesne gerekiyorsa “oluştur”, “kullan” ve “bırak” işlevleri ayrı ayrı yazılır; nesneyi oluşturan DLL onu serbest bırakmaktan da sorumludur.

### 22.6 DLL sorunları

| Belirti | Olası neden | Denetim |
|---|---|---|
| DLL bulunamıyor | Dosya programın yanında değil | `program.exe` klasörü |
| İşlev bulunamıyor | Ad farklı ya da dışa aktarılmamış | `uxb_library_export_audit.py` |
| Program açılırken duruyor | Bağımlı DLL eksik | `libgcc_s_seh-1.dll`, `libstdc++-6.dll` |
| Sonuç anlamsız | Dönüş ya da bağımsız değişken türü yanlış | `CALL` satırındaki tür listesi |
| JavaScript hedefinde ret | DLL web ortamında çalışmaz | Yerel hedef kullanılmalı |

---

## 23. Test ve karşılaştırma araçları

### 23.1 Bir programı motorlarda karşılaştırma

**`uxb_run3.ps1`** programı AST, MIR ve x64 yollarında çalıştırıp sonuçları alt alta yazar:

```powershell
pwsh -NoProfile -File tools\claude\uxb_run3.ps1 -File oyun.uxb -Uxb bin\uxb.exe
```

```text
AST    : toplam=6
MIR    : toplam=6
x64    : toplam=6 [rc=0]
```

Satırlar aynıysa üç yol aynı davranmıştır. Program çok satırlı çıktı verirse satırlar ` | ` ile birleştirilir. `-NativeRepeat <n>` yerel programı birden çok kez çalıştırır; eşzamanlı görev kullanan programlarda sonucun değişip değişmediğini görmek için yararlıdır.

### 23.2 Test arayüzü: `uxb_test_arayuzu.py`

Hem pencereli hem komut satırlı kullanılır. Komutsuz çalıştırıldığında pencere açılır.

| Alt komut | İş |
|---|---|
| `derleyiciler` | Kullanılabilir derleyicileri listeler |
| `paketler` | Test paketlerini listeler |
| `program <dosya>` | Tek programı seçilen motorlarda çalıştırır |
| `matris <klasör>` | Klasördeki bütün testleri motor çizelgesiyle koşar |
| `paket <adlar>` | Bir ya da birkaç test paketini koşar |

```powershell
python tools\test_arayuzu\uxb_test_arayuzu.py --uxb bin\uxb.exe program oyun.uxb --motorlar "MIR,x64,JS,WASM"
```

```powershell
python tools\test_arayuzu\uxb_test_arayuzu.py --uxb bin\uxb.exe matris tests\iterators --motorlar "MIR,x64,JS,WASM" --paralel 4 --html rapor.html
```

`--uxb` ve `--runtime` seçenekleri alt komuttan önce yazılır.

| Sonuç | Anlamı |
|---|---|
| `GECTI` | Çıktı beklenenle aynı |
| `KALDI` | Çıktı ya da çıkış kodu farklı |
| `YOK` | Program çalıştı, fakat karşılaştırılacak beklenti dosyası yok |

`YOK` bir başarısızlık değildir; aracın yargı veremediğini gösterir. Bununla birlikte araç, bütün sonuçlar `GECTI` olmadığından 1 çıkış koduyla bitebilir.

### 23.3 Paket koşucusu: `tests/uxb_test.ps1`

Bütün test paketlerinin ortak girişidir. Aynı derleyiciyle daha önce geçmiş bir paketi yeniden koşmaz.

```powershell
pwsh -NoProfile -File tests\uxb_test.ps1 -Liste
```

```powershell
pwsh -NoProfile -File tests\uxb_test.ps1 -Uxb bin\uxb.exe -Paket iterators -Paralel 2
```

| Seçenek | Etkisi |
|---|---|
| `-Liste` | Paketleri sıra numarasıyla gösterir |
| `-Paket`, `-Haric` | Koşulacak ve atlanacak paketler; `*` kullanılabilir |
| `-Aralik 1-20` | Sıra numarasına göre seçim |
| `-Paralel <n>` | Aynı anda koşacak paket sayısı |
| `-Zorla` | Önbelleği kullanmaz |
| `-ZamanSiniri <sn>` | Paket başına zaman sınırı |
| `-KatalogYenile` | Paket listesini yeniden oluşturur |

Son durum `reports/test_son_durum.md`, koşu geçmişi `reports/test_sonuclari.jsonl`, paket günlükleri `reports/test_loglari` altındadır.

### 23.4 Kanıt üreten koşucu: `tests/turkce_ad/run_tests.py`

Bölüm 16'da anlatılan kanıt klasörlerini üretir:

```powershell
python tests\turkce_ad\run_tests.py --uxb bin\uxb.exe --output build\kanit_yeni --engines MIR x64 --jobs 2
```

| Seçenek | Etkisi |
|---|---|
| `--test-root <klasör>` | Koşulacak test paketi |
| `--only <adlar>` | Yalnız adı verilen testler |
| `--engines <motorlar>` | Yalnız seçilen motorlar |
| `--jobs <1–8>` | Eşzamanlı iş sayısı |
| `--timeout <sn>` | Süreç başına zaman sınırı; varsayılan 90 |
| `--resume` | Yarım kalan koşuyu sürdürür |
| `--native-runtime-dir` | Denenecek çalışma zamanı |
| `--keep-builds` | Ara derleme dosyalarını saklar |

### 23.5 Araç seçimi

| Gereksinim | Araç |
|---|---|
| Tek programın çıktısını üç motorda görmek | `uxb_run3.ps1` |
| JavaScript ve WebAssembly'yi de katmak | `uxb_test_arayuzu.py program` |
| Bir test klasörünü çizelgeyle koşmak | `uxb_test_arayuzu.py matris` |
| Birçok paketi önbellekle koşmak | `tests/uxb_test.ps1` |
| Sonradan denetlenebilir kanıt üretmek | `run_tests.py` |
| İki kanıtı karşılaştırmak | `uxb_hata_oku.py karsilastir` |

---

## 24. Hata okuyucu: `uxb_hata_oku.py`

`tools/diagnostics/uxb_hata_oku.py`, bu kitapta anlatılan inceleme sırasını uygulayan bir Python betiğidir. Derleme çıktısını okur; hatanın kodunu, Türkçe açıklamasını, kaynak satırını, önerisini ve bakılacak dosyayı gösterir. Yalnız standart Python kitaplığını kullanır ve proje dosyalarını değiştirmez. Kaynak metni Ek F'dedir.

### 24.1 Komutlar

| Komut | İş |
|---|---|
| `yuva [klasör]` | Bir derleme çıktısını açıklar; klasör verilmezse `build` altındaki en yeni koşuyu seçer |
| `derle <program>` | Programı `uxb` ile işler ve sonucu açıklar |
| `kod <kod>` | Hata kodunu ya da derleyici çıkış kodunu açıklar |
| `ara <metin>` | Hata kataloğunda metin arar |
| `liste [--markdown]` | Bütün kodları listeler |
| `test <klasör>` | Test kanıtındaki düşüşleri sınıflandırır |
| `karsilastir <eski> <yeni>` | İki test kanıtını karşılaştırır |

### 24.2 İlk kullanım

Bir derleme hata verdikten sonra proje kökünde şu komut yeterlidir:

```powershell
python tools\diagnostics\uxb_hata_oku.py
```

Eksik ayraç örneğinin çıktısı:

```text
========================================================================
Koşu     : <koşu_kimliği>
Sonuç    : FAIL
Kaynak   : <klasör>\sozdizimi.uxb
Klasör   : <proje>\build\son
========================================================================

HATA 1: PARSER_STMT_FAIL
  Açıklama : Deyim çözümlenemedi; eksik ya da yanlış yerde bir öge var
  Genel kod: PARSER_DIAGNOSTIC
  Aşama    : Ayrıştırıcı
  İleti    : [PARSER_STMT_FAIL] [2:11] missing ) near EOL('') @2:11
  Konum    : <klasör>\sozdizimi.uxb, 2. satır, 11. sütun (dayanak: tanı kaydı)
          1 | DIM a AS I32
    >     2 | a = (1 + 2
            |           ^
          3 | PRINT a
  Öneri    : Gösterilen satırda eksik ayraç, sözcük ya da blok sonu arayın.
  Bakılacak: logs/parse_errors.txt
```

| Satır | Okunuşu |
|---|---|
| `HATA 1` | En özel hata kodu |
| `Genel kod` | Aynı hatanın aşama düzeyindeki kodu |
| `dayanak` | Konumun tanı kaydından mı, ileti metninden mi alındığı |
| `>` ve `^` | Hatalı satır ve sütun |
| `Bakılacak` | Yuva içinde açılacak sonraki dosya |

### 24.3 Programı derleyip açıklama

```powershell
python tools\diagnostics\uxb_hata_oku.py derle oyun.uxb --fiil bld
```

| Seçenek | Etkisi |
|---|---|
| `--fiil` | `run`, `bld`, `mir`, `jsw` ya da `wat`; varsayılan `run` |
| `--uxb <yol>` | Kullanılacak derleyici; verilmezse `UXB_EXE`, ardından `bin/uxb.exe` |
| `--cikti <klasör>` | Çıktıyı saklar; verilmezse geçici klasör kullanılır ve iş bitince silinir |
| `--sure <sn>` | Zaman sınırı; varsayılan 120 |
| `--ek=<seçenek>` | Derleyiciye ek seçenek geçirir; yinelenebilir |
| `--json` | Sonucu başka programların okuyabileceği biçimde yazar |

Üretilen EXE kullanılacaksa `--cikti` verilmelidir; aksi hâlde program geçici klasörle birlikte silinir. Klavyeden girdi bekleyen programlar bu komutla değil, doğrudan `uxb run` ile çalıştırılır.

### 24.4 Kod sorgulama

```powershell
python tools\diagnostics\uxb_hata_oku.py kod UXB_DIV_ZERO
```

```text
UXB_DIV_ZERO
  Açıklama : Sıfıra bölme
  İngilizce: Division by zero
  Aşama    : Çalışma zamanı
  Öneri    : Program derlenmiş, çalışırken durmuştur; sıfıra bölme, dizi sınırı, dosya ve değer aralığı denetlenir.
  Bakılacak: json/execution/
```

Çıkış kodları da aynı komutla sorgulanır: `kod 13` MIR yorumlayıcı hatasını açıklar. Kodun tamamı bilinmiyorsa `ara "sıfır"` gibi bir metin araması yapılır.

### 24.5 Test kanıtlarını inceleme

```powershell
python tools\diagnostics\uxb_hata_oku.py test build\kanit_yeni
```

```powershell
python tools\diagnostics\uxb_hata_oku.py karsilastir build\kanit_eski build\kanit_yeni
```

Karşılaştırma çıktısı Bölüm 17'deki sınıfları kullanır:

```text
UYARI: <paket> paketinde beklentiler değişmiş; fark yalnız derleyiciye bağlanamaz.
Gerileme    : 0
Düzelme     : 11
Süren hata  : 0
Süreklilik  : 96
Yeni kapsam : 0
Kapsam kaybı: 0
```

Paketler klasör adına göre eşlenir; bu nedenle iki kanıtta da aynı paket klasörü adı kullanılmalıdır.

### 24.6 Çalışma yöntemi

```mermaid
flowchart TD
    A["run_manifest.json"] --> B{"status"}
    B -->|"FAIL"| C["all_diagnostics.json"]
    B -->|"RUNNING"| D["layer_events.log<br/>açık kalan aşama"]
    B -->|"PASS"| E["üretilen dosyalar<br/>gerçekten var mı"]
    C --> F{"session_id aynı mı"}
    F -->|"Hayır"| G["eski kayıt sayılır,<br/>okunmaz"]
    F -->|"Evet"| H["en özel kod seçilir"]
    H --> I["konum tanıdan,<br/>yoksa iletiden bulunur"]
    I --> J["katalog açıklaması,<br/>kaynak satırı ve öneri"]
```

| Güçlük | Betiğin çözümü |
|---|---|
| Üç farklı JSON biçimi | Zarf, düz nesne ve dizi aynı içeriğe indirgenir |
| Eski koşudan kalan tanı | `session_id` ile `run_id` karşılaştırılır |
| Satırı 0 yazılan hata | `[line s:k]`, `[s:k]` ve `dosya.uxb:s` biçimleri iletide aranır |
| Konumu hiç bilinmeyen hata | İletide geçen adın bulunduğu satırlar “olası satır” olarak gösterilir |
| Genel ve özel kodun birlikte bulunması | İletideki özel kod öne alınır |

### 24.7 Çıkış kodları ve sınırlar

| Kod | Anlamı |
|---:|---|
| 0 | Hata yok; karşılaştırmada gerileme yok |
| 1 | Hata, düşen test ya da gerileme var |
| 2 | Dosya bulunamadı, okunamadı ya da kod bilinmiyor |

Betik derleyicinin kaydettiği hataları açıklar. Programın yanlış sonuç vermesi gibi hata kaydı oluşturmayan mantık yanlışlarını bulamaz. “Olası satır” listesi bir ipucudur; hatalı satır listede birden çok satır arasından seçilir. FreeBASIC iletilerini, yani derleyicinin kendi derleme günlüğünü çözümlemez.

Betiğin testleri şu komutla koşulur:

```powershell
python tests\diagnostics\test_uxb_hata_oku.py
```

---

# Ekler

## Ek A. Dosya dizini

| Dosya | Konum | Bölüm |
|---|---|---|
| `active_bind_plan.json` | `<yuva>/json/build` | 10.9 |
| `all_diagnostics.json` | `<yuva>/json/diagnostics` | 10.7 |
| `ast.json` | `<yuva>/json/frontend/parser` | 10.2 |
| `ast_exec_result.json` | `<yuva>/json/execution` | 10.6 |
| `backend_matrix.json` | `<yuva>/json/backend` | 10.5 |
| `build_all.stderr.txt` | `<yuva>/exe/x64_build` | 7 |
| `build_result.json` | `runtime/<derleme_adı>` | 3.3 |
| `calisma_gunlugu.tsv` | çıktı kökü | 4.4 |
| `canonical_mir.json` | `<yuva>/json/mir` | 10.4 |
| `compiler_hosts.json` | `compiler` | 3.2 |
| `derleme.log` | `<build_kimliği>` | 16.2 |
| `enums.json` | `<yuva>/json/semantic` | 10.3 |
| `error_summary.json` | `<yuva>/json/diagnostics` | 10.7 |
| `exe_artifact_manifest.json` | `<yuva>/json/backend/x64` | 10.5 |
| `<kaynak_adı>.hata.log` | `<yuva>/logs` | 11.1 |
| `layer_events.log` | `<yuva>/logs` | 11.2 |
| `layer_timing.json` | `<yuva>/json/live` | 10.8 |
| `layouts.json` | `<yuva>/json/semantic` | 10.3 |
| `lexer_diagnostics.json` | `<yuva>/json/frontend/lexer` | 10.2, 14.2 |
| `mir_verify_semantic.json` | `<yuva>/json/mir` | 10.4 |
| `parse_errors.txt` | `<yuva>/logs` | 11.3 |
| `preprocess_result.json` | `<yuva>/json/frontend/preprocess` | 10.2 |
| `program.exe` | `<yuva>/exe/x64_build` | 7 |
| `report.json` | `<yuva>/json/backend/<hedef>` | 10.5 |
| `result.json` | `<test_paketi>/<test_adı>/<motor>` | 16.5 |
| `run_identity.json` | `<test_paketi>` | 16.3 |
| `run_manifest.json` | `<yuva>/json` | 10.1 |
| `runtime_route_matrix.json` | `<yuva>/json/runtime` | 10.9 |
| `runtime_trace.json` | `<yuva>/json/execution` | 10.6 |
| `semantic_mir.json` | `<yuva>/json/mir` | 10.4 |
| `session_live.json` | `<yuva>/json/live` | 10.8 |
| `summary.json` | `<test_paketi>` | 16.4 |
| `symbols.json` | `<yuva>/json/semantic` | 10.3 |
| `tokens.json` | `<yuva>/json/frontend/lexer` | 10.2 |
| `types.json` | `<yuva>/json/semantic` | 10.3 |
| `uxbasic.log`, `uxbasic.hata.log` | `<yuva>/logs` | 11 |
| `validate_all_gate.json` | `json/validate_all` | 3.4 |
| `vscode_diagnostics.json` | `<yuva>/json/live` | 10.8 |

## Ek B. Terimler sözlüğü

| Terim | Açıklama |
|---|---|
| Aday derleyici | Kabul edilmeden önce denenen `uxb.exe` sürümü |
| Arka uç | Ara gösterimi hedef koda çeviren derleyici bölümü |
| Assembly | Makine komutlarının okunabilir metin karşılığı |
| AST | Söz dizimi ağacı; programın yapısını gösteren ağaç |
| Bağlayıcı | Nesne dosyalarını ve kitaplıkları tek programda birleştiren araç |
| CSV, TSV | Virgülle ve sekmeyle ayrılmış çizelge metinleri |
| Çalışma zamanı | Program çalışırken kullanılan ortak hizmet kitaplığı |
| DLL | Programların çalışırken yüklediği Windows kitaplığı |
| Gerileme | Önceden doğru çalışan davranışın bozulması |
| JSON | Alan adı ve değerlerden oluşan yapılandırılmış metin biçimi |
| MIR | Hedeflerin ortak kullandığı ara gösterim |
| Motor | Programı yorumlayan ya da derleyip çalıştıran yol |
| Nesne dosyası | Makine kodu içeren, henüz bağlanmamış dosya |
| Ön uç | Kaynağı okuyup anlamını denetleyen derleyici bölümü |
| Özet (hash) | İçerikten hesaplanan parmak izi |
| Sözcük birimi | Ad, sayı, işleç gibi en küçük anlamlı parça |
| Şema | Bir belgenin alanlarını tanımlayan biçim adı ve sürümü |
| Tanı | Derleyicinin bildirdiği bilgi, uyarı ya da hata kaydı |
| Yorumlayıcı | Programı yürütülebilir dosya üretmeden çalıştıran bölüm |
| Sarmalayıcı | DLL çağrısını sıradan bir işlev gibi gösteren uXBasic kodu |
| Yuva | Bir `uxb` komutunun bütün çıktılarını yazdığı klasör; örneğin `build/son` |
| Zarf | Belgeye özgü içeriği saran ortak başlık |

## Ek C. Genel hata sınıfları

Genel sınıf kodu hatanın kaynağını gösterir; hatanın ne olduğunu yapısal kod açıklar.

| Kod | Sınıf | Türkçe ileti | İngilizce ileti | Bakılacak yer |
|---|---|---|---|---|
| `E.0001` | General | Genel derleyici bildirimi | General compiler message | logs/ |
| `E.0010` | CLI | Komut satırı argüman hatası | Command line argument error | terminal iletisi |
| `E.0020` | I18N | Dil dosyası ya da ileti yerelleştirme hatası | Language file or message localization error | terminal iletisi |
| `E.0030` | Path | Dosya ya da çıktı yolu doğrulama hatası | File path or output path validation error | json/run_manifest.json |
| `E.0040` | Report | Rapor ya da JSON yazma hatası | Report or JSON writing error | logs/ |
| `E.0100` | Lexer | Sözcük çözümleme (lexer) hatası | Lexer/tokenization error | json/frontend/lexer/lexer_diagnostics.json |
| `E.0110` | Preprocessor | Önişlemci/meta komut hatası | Preprocessor/meta command error | json/frontend/preprocess/preprocessed.uxb |
| `E.0120` | Include | INCLUDE işleme hatası | Include processing error | json/frontend/preprocess/preprocessed.uxb |
| `E.0200` | Parser | Sözdizimi (parser) hatası | Parser/syntax error | logs/parse_errors.txt |
| `E.0210` | AST | AST sözleşme ya da yapı hatası | AST contract or AST structure error | json/frontend/parser/ast.json |
| `E.0300` | Semantic | Anlamsal çözümleme hatası | Semantic analysis error | json/semantic/symbols.json |
| `E.0310` | Type | Tür çıkarımı ya da tür uyuşmazlığı hatası | Type inference or type mismatch error | json/semantic/symbols.json |
| `E.0320` | Layout | Yerleşim ya da bellek modeli hatası | Layout or memory model error | json/semantic/layouts.json |
| `E.0400` | MIR | MIR indirgeme ya da doğrulama hatası | MIR lowering or verification error | json/mir/mir_verify_semantic.json |
| `E.0410` | Interpreter | Yorumlayıcı çalıştırma hatası | Interpreter execution error | json/execution/ |
| `E.0500` | Backend | Arka uç/kod üretim hatası | Backend/code generation error | json/backend/backend_matrix.json |
| `E.0510` | X64 | x64 kod üretim hatası | x64 code generation error | exe/x64_build/build_all.stderr.txt |
| `E.0530` | JS | JavaScript arka uç hatası | JavaScript backend error | json/backend/js/report.json |
| `E.0540` | WAT | WAT/WASM arka uç hatası | WAT/WASM backend error | json/backend/wasm/report.json |
| `E.0550` | Browser | Tarayıcı çıktısı üretim hatası | Browser artifact generation error | web/browser/ |
| `E.0600` | Runtime | Çalışma zamanı ya da servis hatası | Runtime or service error | json/execution/ |
| `E.0610` | FFI | DLL/API/FFI hatası | DLL/API/FFI error | json/build/active_bind_plan.json |
| `E.0620` | BIG | BIG sayı çalışma zamanı/tür hatası | BIG number runtime/type error | json/execution/ |
| `E.0700` | Test | Kapı/test koşucusu hatası | Gate/test runner error | summary.json |
| `E.0800` | Internal | İç tutarlılık hatası | Internal consistency error | logs/ |

## Ek D. Yapısal hata kodlarının tam listesi

Liste `i18n/hata_katalogu.csv` kataloğundaki 349 yapısal kodun tamamını içerir ve sınıflara ayrılmıştır. “Kaynak” sütunu kodu kullanan dosyalardan birini, `+n` aynı kodun geçtiği diğer dosyaların sayısını verir. Kısa çizgi, kodun taranan kaynaklarda (`src`, `native/uxb_runtime`, `runtime`) kullanım yeri olarak bulunmadığını gösterir; 1 kod bu durumdadır. Böyle bir kod çalışma anında parçalardan kuruluyor, bir araç tarafından üretiliyor ya da artık kullanılmıyor olabilir.

Liste her zaman güncel katalogdan yeniden üretilebilir:

```powershell
python tools\diagnostics\uxb_hata_oku.py liste --markdown
```

**Sınıf özeti**

| Sınıf | Aşama | Kod sayısı | İlk yapılacak iş |
|---|---|---:|---|
| Runtime | Çalışma zamanı | 91 | Program derlenmiş, çalışırken durmuştur; sıfıra bölme, dizi sınırı, dosya ve değer aralığı denetlenir. |
| Preprocessor | Önişlemci | 44 | %% ile başlayan yönergenin yazımını ve blok sonunu denetleyin. |
| Type | Tür denetimi | 35 | Değişkenin bildirilen türünü ve verilen değerin türünü karşılaştırın. |
| Semantic | Anlam denetimi | 26 | Adın tanımını, görünürlüğünü ve kullanım kuralını denetleyin. |
| CLI | Komut satırı | 26 | Komutu ve seçenek adlarını denetleyin; `uxb hlp <fiil>` geçerli seçenekleri gösterir. |
| Parser | Ayrıştırıcı | 23 | Gösterilen satırda eksik ayraç, sözcük ya da blok sonu arayın. |
| X64 | x64 üretimi | 22 | Assembly ve bağlama iletilerini okuyun. |
| Report | Rapor yazma | 10 | Çıktı klasörünün yazılabilir olduğunu ve diskte yer bulunduğunu denetleyin. |
| FFI | Dış işlev çağrısı | 9 | DLL adını, işlev adını ve bağımsız değişken türlerini denetleyin. |
| Include | Dosya içerme | 9 | INCLUDE satırındaki göreli yolu ve dosya uzantısını denetleyin. |
| Task | Görev ve kilit | 9 | Görevlerin birbirini beklemesini ve kilitlerin bırakılmasını denetleyin. |
| Interpreter | Yorumlayıcı | 7 | İletide belirtilen satırdaki işlemi ve değişken değerlerini denetleyin. |
| Path | Dosya yolu | 5 | Dosyanın varlığını, yolun yazımını ve erişim iznini denetleyin. |
| MIR | MIR | 5 | Hatayı veren yapıyı küçük bir programa indirip yeniden deneyin. |
| LibraryType | Kütüphane türü | 4 | Kütüphane türünün seçilen hedefte desteklenip desteklenmediğini denetleyin. |
| Backend | Arka uç | 4 | Yapının seçilen hedefte desteklenip desteklenmediğini denetleyin. |
| Lexer | Sözcükleyici | 3 | Kapanmamış tırnak, hatalı sayı ya da tanınmayan karakter arayın. |
| JS | JavaScript üretimi | 3 | Kullanılan özelliğin JavaScript hedefindeki desteğini denetleyin. |
| WAT | WebAssembly üretimi | 3 | Kullanılan özelliğin WebAssembly hedefindeki desteğini denetleyin. |
| Browser | Tarayıcı | 3 | Özelliğin tarayıcı ortamı gerektirip gerektirmediğini denetleyin. |
| Layout | Bellek yerleşimi | 2 | Kayıt türünün alanlarını denetleyin. |
| I18N | İleti dili | 1 | Dil seçeneği olarak tr ya da en kullanın. |
| General | Genel | 1 | İletinin seviyesini denetleyin; bilgi kaydı olabilir. |
| Internal | Derleyici içi | 1 | Hata programda olmayabilir; en küçük örnekle birlikte bildirin. |
| BIG | Büyük sayı | 1 | Büyük sayı kitaplığının ve kullanılan türün desteğini denetleyin. |
| Test | Test denetimi | 1 | Test koşucusunun günlüğünü inceleyin. |
| WASM | WebAssembly üretimi | 1 | Kullanılan özelliğin WebAssembly hedefindeki desteğini denetleyin. |

### D.1 Runtime — Çalışma zamanı

| Kod | Açıklama | Kaynak |
|---|---|---|
| `RUNTIME_FAMILY_MISSING` | Çalışma zamanı servis ailesi eksik | `runtime_service_gate.fbs` |
| `RUNTIME_HANDLER_MISSING` | Çalışma zamanı servisinin işleyicisi yok | `runtime_service_gate.fbs` |
| `RUNTIME_HANDLER_UNDECLARED` | Çalışma zamanı servis işleyicisi bildirilmemiş | `runtime_service_gate.fbs` |
| `RUNTIME_SERVICE_MISSING` | Çalışma zamanı servisi eksik | `runtime_service_gate.fbs` |
| `RUNTIME_SIGNATURE_MISSING` | Çalışma zamanı servis imzası eksik | `runtime_service_gate.fbs` |
| `RUNTIME_SIGNATURE_PARSE_FAIL` | Çalışma zamanı servis imzası çözümlenemedi | `runtime_service_gate.fbs` |
| `RUNTIME_TARGET_MISSING` | Çalışma zamanı servis hedefi eksik | `runtime_service_gate.fbs` |
| `RUNTIME_TARGET_STATUS_MISSING` | Çalışma zamanı servis hedef durumu eksik | `runtime_service_gate.fbs` |
| `RUNTIME_TEST_MISSING` | Çalışma zamanı servis testi eksik | `runtime_service_gate.fbs` |
| `UXB_ARRAY_BOUNDS` | Dizi indisi sınır dışında | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_ARRAY_INDEX` | Geçersiz dizi indisi | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_ARRAY_MEMORY_REF` | Geçersiz dizi bellek başvurusu | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_ARRAY_MEMORY_REF_WIDTH` | Geçersiz dizi bellek başvurusu genişliği | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_ARRAY_SIZE` | Geçersiz dizi boyutu | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_ARRAY_TARGET_MISSING` | Dizi hedefi yok | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_BAD_CONSOLE_SINK` | Geçersiz konsol çıktı hedefi | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_BAD_HOST_PROVIDER` | Geçersiz ana makine sağlayıcısı | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_BIG_OP_FAILED` | büyük sayı işlemi başarısız | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_BIG_OP_UNSUPPORTED` | büyük sayı işlemi desteklenmiyor | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_CHR_RANGE` | CHR kod noktası aralık dışında | `js_runtime_embedded_generated.fbs` +6 |
| `UXB_CLASS_NOT_REGISTERED` | CLASS kayıtlı değil | `js_runtime_embedded_generated.fbs` +2 |
| `UXB_COLLECTION_INDEX` | Koleksiyon indisi aralık dışında | `js_runtime_embedded_generated.fbs` +2 |
| `UXB_COLLECTION_MISSING` | Koleksiyon yok | `js_runtime_embedded_generated.fbs` +5 |
| `UXB_COLLECTION_OP` | Koleksiyon işlemi desteklenmiyor | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_CONSTRUCTOR_NOT_FOUND` | Kurucu bulunamadı | `js_runtime_embedded_generated.fbs` +2 |
| `UXB_CONTRACT_ENSURES` | Son koşul (ENSURES) ihlal edildi | `semantic_contracts.fbs` |
| `UXB_CONTRACT_REQUIRES` | Ön koşul (REQUIRES) ihlal edildi | `semantic_contracts.fbs` |
| `UXB_DATA_EXHAUSTED` | READ: okunacak DATA kalmadı | `js_runtime_embedded_generated.fbs` +6 |
| `UXB_DATA_LABEL_UNKNOWN` | RESTORE: bilinmeyen DATA etiketi | `js_runtime_embedded_generated.fbs` +6 |
| `UXB_DESTRUCTOR_NOT_FOUND` | Yok edici bulunamadı | `js_runtime_embedded_generated.fbs` +2 |
| `UXB_DIV_ZERO` | Sıfıra bölme | `js_runtime_embedded_generated.fbs` +4 |
| `UXB_EXTFP_RUNTIME_SYMBOL_MISSING` | Dış kayan nokta çalışma zamanı simgesi eksik | `extfp_lowering_contract.fbs` |
| `UXB_FILE_BINARY_INTEGER_REQUIRED` | ikili dosya değeri tamsayı olmalı | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_FILE_BINARY_MODE` | ikili dosya kipi gerekli | `js_runtime_embedded_generated.fbs` +3 |
| `UXB_FILE_CHANNEL_IN_USE` | dosya kanalı zaten kullanımda | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_FILE_CHANNEL_RANGE` | dosya kanalı aralık dışında | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_FILE_IO` | dosya giriş/çıkış hatası | `js_runtime_embedded_generated.fbs` +2 |
| `UXB_FILE_KILL` | dosya silinemedi | `parser_stmt_io.fbs` |
| `UXB_FILE_MKDIR` | dizin oluşturulamadı | `parser_stmt_io.fbs` |
| `UXB_FILE_MODE` | dosya kipi geçersiz | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_FILE_NAME` | dosyanın adı değiştirilemedi | `parser_stmt_io.fbs` |
| `UXB_FILE_NOT_OPEN` | dosya kanalı açık değil | `js_runtime_embedded_generated.fbs` +2 |
| `UXB_FILE_NOT_READABLE` | dosya kanalı okunabilir değil | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_FILE_NOT_WRITABLE` | dosya kanalı yazılabilir değil | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_FILE_OPEN` | dosya kanalı geçersiz | `js_runtime_embedded_generated.fbs` +5 |
| `UXB_FILE_POSITION` | dosya konumu geçersiz | `js_runtime_embedded_generated.fbs` +3 |
| `UXB_FILE_PRINT_CONTEXT` | PRINT dosya bağlamı geçersiz | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_FILE_PROVIDER_MISSING` | dosya sağlayıcısı eksik | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_FILE_READ_PAST_END` | dosya okuması dosya sonunu aştı | `js_runtime_embedded_generated.fbs` +3 |
| `UXB_FILE_RECORD_LENGTH` | dosya kayıt uzunluğu geçersiz | `js_runtime_embedded_generated.fbs` +2 |
| `UXB_FILE_RMDIR` | dizin kaldırılamadı | `parser_stmt_io.fbs` |
| `UXB_FILE_TRANSFER_WIDTH` | dosya aktarım genişliği geçersiz | `js_runtime_embedded_generated.fbs` +3 |
| `UXB_GETKEY_NO_INPUT` | GETKEY için girdi yok | `js_runtime_embedded_generated.fbs` +5 |
| `UXB_GRAPHEME_PROVIDER_MISSING` | grafem sağlayıcısı eksik | `js_runtime_embedded_generated.fbs` +3 |
| `UXB_HOST_BINDING_MISSING` | Ana makine bağlantısı eksik | `js_runtime_embedded_generated.fbs` +3 |
| `UXB_INKEY_FLAGS` | INKEY bayrakları geçersiz | `js_runtime_embedded_generated.fbs` +5 |
| `UXB_INTERP_ERR_DIV_ZERO` | Sıfıra bölme | `js_runtime_embedded_generated.fbs` +5 |
| `UXB_ITER_HANDLE` | Geçersiz yineleyici tutamacı | `js_runtime_embedded_generated.fbs` +2 |
| `UXB_ITER_POLICY` | Geçersiz yineleyici politikası | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_ITER_PROVIDER` | Yineleyici sağlayıcısı eksik | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_LAMBDA_NULL` | lambda değeri boş | `semantic_lambda.fbs` |
| `UXB_LEN_ASCII` | LEN seçicisi ASCII metin ister | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_LEN_SELECTOR` | Geçersiz LEN seçicisi | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_MEMORY_RANGE` | Bellek adresi aralık dışında | `js_runtime_embedded_generated.fbs` +2 |
| `UXB_MEMORY_SEQUENCE_LENGTH` | Geçersiz bellek dizisi uzunluğu | `js_runtime_embedded_generated.fbs` +2 |
| `UXB_MEMORY_WIDTH` | Geçersiz bellek erişim genişliği | `js_runtime_embedded_generated.fbs` +2 |
| `UXB_METHOD_NOT_FOUND` | Yöntem bulunamadı | `js_runtime_embedded_generated.fbs` +2 |
| `UXB_MOD_ZERO` | Sıfıra göre kalan (MOD) | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_OBJECT_TARGET_MISSING` | Nesne yok | `js_runtime_embedded_generated.fbs` +2 |
| `UXB_POINTER_UNAVAILABLE` | Ham işaretçiler bu hedefte yok | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_PROGRAM_END` | Program sonlandı (END) | `js_runtime_embedded_generated.fbs` +2 |
| `UXB_RECORD_ARRAY_TYPE` | Kayıt dizisi türü uyuşmuyor | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_REF_BOUNDS` | REF indisi sınır dışında | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_REF_STALE` | Geçersiz ya da süresi dolmuş REF | `js_runtime_embedded_generated.fbs` +3 |
| `UXB_REF_TARGET_MISSING` | REF hedefi yok | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_RUNTIME_SERVICE_HANDLER_MISSING` | Çalışma zamanı servis işleyicisi eksik | `runtime_service_matrix.fbs` |
| `UXB_RUNTIME_SERVICE_SIGNATURE_MISMATCH` | Çalışma zamanı servis imzası uyuşmuyor | `main_program_entry.fbs` +3 |
| `UXB_RUNTIME_SERVICE_TARGET_MISSING` | Çalışma zamanı servisi bu hedefte yok | `runtime_service_matrix.fbs` |
| `UXB_RUNTIME_SERVICE_UNKNOWN` | Bilinmeyen çalışma zamanı servisi | `runtime_service_matrix.fbs` |
| `UXB_RUNTIME_STRTOD_MISSING` | Gerekli Windows sayı çözümleyicisi ucrtbase.dll!strtod bulunamadı | `float_text.fbs` |
| `UXB_RUN_NODE_MISSING` | node başlatılamadı (Node.js kurulu ve PATH'te olmalı) | `main_program_entry.fbs` |
| `UXB_SHELL_FAILED` | SHELL komutu başarısız | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_STATIC_METHOD_NOT_FOUND` | Statik yöntem bulunamadı | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_STREAM_CONSUMED` | akış yalnızca bir kez tüketilebilir | `semantic_generator.fbs` |
| `UXB_STRING_CODE` | Geçersiz STRING karakter kodu | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_STRING_COUNT` | Geçersiz STRING sayısı | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_TEXT_INVALID_UTF8` | metin geçerli UTF-8 değil | `uxb_text_len.fbs` +1 |
| `UXB_TUPLE_INDEX_RANGE` | TUPLE indisi aralık dışında | `semantic_tuple.fbs` |
| `UXB_UNION_FIELD_RANGE` | UNION alanı aralık dışında | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_UNION_FIELD_TYPE` | UNION alan türü uyuşmuyor | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_VTABLE_SLOT_MISSING` | Sanal yöntem tablosu yuvası eksik | `js_runtime_embedded_generated.fbs` +2 |

### D.2 Preprocessor — Önişlemci

| Kod | Açıklama | Kaynak |
|---|---|---|
| `ASSET_REQUIRED_MISSING` | Gerekli varlık dosyası bulunamadı | `preprocess_package.fbs` |
| `ASSET_SANDBOX_ESCAPE` | Varlık yolu SANDBOX_ROOT klasörünün dışında | `preprocess_package.fbs` |
| `ASSET_TARGET_UNSAFE` | Varlık hedef yolu güvenli değil | `preprocess_package.fbs` |
| `EXPORT_BASIC_FUNCTION_MISSING` | %%EXPORT_BASIC programda tanımlı olmayan bir işlevi adlandırıyor | `backend_web_pipeline.fbs` |
| `EXPORT_BASIC_SIGNATURE_INVALID` | %%EXPORT_BASIC imzası DÖNÜŞ(PARAM,PARAM) biçiminde değil | `backend_web_pipeline.fbs` |
| `EXPORT_BASIC_SIGNATURE_MISMATCH` | %%EXPORT_BASIC imzası işlevle uyuşmuyor | `backend_web_pipeline.fbs` |
| `GEN_FILE_KIND_MISMATCH` | Üretilen dosya JSON diye bildirilmiş ama metni geçerli JSON değil | `main_output_contract_bridge.fbs` |
| `GEN_FILE_NO_BLOCK` | %%GEN_FILE için %%GEN_BLOCK yok (boş dosya yazıldı) | `main_output_contract_bridge.fbs` |
| `JSON_BLOCK_INVALID` | JSON bloğu geçerli JSON değil | `preprocess_package.fbs` |
| `MANIFEST_REQUIRED_MISSING` | Gerekli manifest anahtarı hiç verilmedi | `preprocess_engine.fbs` |
| `META_BLOCK_END_MISSING` | Meta bloğunun bitiş yönergesi yok | `preprocess_block_scanner.fbs` |
| `META_UNKNOWN_DIRECTIVE` | Bilinmeyen meta yönergesi | `preprocess_engine.fbs` |
| `META_UNMATCHED_END` | Başlangıcı olmayan meta bitiş yönergesi | `preprocess_engine.fbs` |
| `PREPROCESSOR_ALIAS_CYCLE` | Döngüsel takma ad | `preprocess_engine.fbs` |
| `PREPROCESSOR_ASSERT_META_FAILED` | %%ASSERT_META koşulu sağlanmadı | `preprocess_engine.fbs` |
| `PREPROCESSOR_ASSET_MISSING` | Varlık dosyası bulunamadı | `preprocess_package.fbs` |
| `PREPROCESSOR_ASSET_SEPARATOR` | Varlık yönergesinde kaynak ile hedef virgülle ayrılır | `preprocess_engine.fbs` |
| `PREPROCESSOR_BLOCK_SCAN_FAILED` | Önişlemci bloğu taranamadı | `preprocess_engine.fbs` |
| `PREPROCESSOR_DATA_JSON_EMPTY` | DATA_JSON içinde JSON_SET / JSON_ARRAY verisi yok | `preprocess_package.fbs` |
| `PREPROCESSOR_DEPRECATED_SYNTAX` | Geçersiz %%DEPRECATED yazımı | `preprocess_engine.fbs` |
| `PREPROCESSOR_EXPANDLIMIT_INVALID` | %%EXPANDLIMIT 1 ile 10000000 arasında bir sayı ister | `preprocess_engine.fbs` |
| `PREPROCESSOR_LOCKED_META_WRITE` | Kilitli meta değeri değiştirilemez | `preprocess_engine.fbs` |
| `PREPROCESSOR_LOOP_CONTROL_OUTSIDE_LOOP` | Döngü dışında döngü denetim yönergesi | `preprocess_engine.fbs` |
| `PREPROCESSOR_LOOP_END_MISMATCH` | Döngü bitiş yönergesi başlangıcıyla uyuşmuyor | `preprocess_engine.fbs` |
| `PREPROCESSOR_LOOP_END_WITHOUT_START` | Başlangıcı olmayan döngü bitiş yönergesi | `preprocess_engine.fbs` |
| `PREPROCESSOR_LOOP_SCANNER_DID_NOT_CONSUME` | Önişlemci döngüsü okunamadı | `preprocess_engine.fbs` |
| `PREPROCESSOR_MANIFEST_DIRECTIVE_FAILED` | Manifest yönergesi başarısız | `preprocess_engine.fbs` |
| `PREPROCESSOR_MANIFEST_REQUIRE_SYNTAX` | %%MANIFEST_REQUIRE bir manifest anahtarı ister | `preprocess_engine.fbs` |
| `PREPROCESSOR_MD_CSS_MISSING` | Markdown CSS dosyası bulunamadı | `preprocess_package.fbs` |
| `PREPROCESSOR_MINIFY_SYNTAX` | Geçersiz %%MINIFY yazımı | `preprocess_engine.fbs` |
| `PREPROCESSOR_OUTDIR_UNSAFE` | Güvenli olmayan çıktı klasörü | `preprocess_engine.fbs` |
| `PREPROCESSOR_README_EXISTS` | README uXBasic tarafından üretilmemiş, olduğu gibi bırakıldı | `preprocess_package.fbs` |
| `PREPROCESSOR_SECTION_NAME_MISSING` | %%SECTION bir bölüm adı ister | `preprocess_engine.fbs` |
| `PREPROCESSOR_SECTION_NESTING_LIMIT` | %%SECTION çok derin iç içe | `preprocess_engine.fbs` |
| `PREPROCESSOR_TEMPLATE_FILE_MISSING` | %%TEMPLATE bir ad ve bir dosya ister | `preprocess_engine.fbs` |
| `PREPROCESSOR_TEMPLATE_FILE_NOT_FOUND` | Şablon dosyası bulunamadı | `preprocess_engine.fbs` |
| `PREPROCESSOR_TEMPLATE_LIMIT` | Çok fazla şablon | `preprocess_block_scanner.fbs` +1 |
| `PREPROCESSOR_TEMPLATE_NAME_INVALID` | Geçersiz şablon adı (harf, rakam, _) | `preprocess_block_scanner.fbs` |
| `PREPROCESSOR_TEMPLATE_PATH_UNSAFE` | Güvenli olmayan şablon yolu | `preprocess_engine.fbs` |
| `PREPROCESSOR_TEMPLATE_PLACEHOLDER_UNDEFINED` | Şablon yer tutucusunun değeri yok | `preprocess_engine.fbs` |
| `PREPROCESSOR_TEMPLATE_UNDEFINED` | Tanımsız şablon | `preprocess_engine.fbs` |
| `PREPROCESSOR_TEMPLATE_USE_SYNTAX` | Geçersiz %%TEMPLATE_USE yazımı | `preprocess_engine.fbs` |
| `PREPROCESS_PATH_EMPTY` | Yol boş | `preprocess_path_policy.fbs` |
| `UXB_PREPROCESS_FAILED` | Önişleme başarısız | `main_program_entry.fbs` |

### D.3 Type — Tür denetimi

| Kod | Açıklama | Kaynak |
|---|---|---|
| `TIPN_SATURATE` | Sabit türün normal aralığının dışında, sınıra çekildi | `semantic_tipn.fbs` |
| `TYPE_INFER_MISSING` | Yerleşik işlevin dönüş türü kayıtlı değil | `type_builtin_registry.fbs` |
| `UXB_ARG_TYPE` | argüman | `semantic_step3_gate.fbs` |
| `UXB_BIG_VALUE` | geçersiz büyük sayı değeri | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_CAST_FAILED` | İstenen tür dönüşümü başarısız oldu | `mir_lower_expr.fbs` |
| `UXB_COLLECTION_CALL` | kap çağrısı geçersiz | `semantic_value_copy.fbs` |
| `UXB_COLLECTION_KEY` | kap anahtarı geçersiz | `js_runtime_embedded_generated.fbs` +4 |
| `UXB_COLLECTION_RECORD` | kap kaydı geçersiz | `semantic_step3_gate.fbs` |
| `UXB_DIM_BOUND_FLOAT` | dizi sınırı tamsayı olmalı | `semantic_step3_gate.fbs` |
| `UXB_EXTFP_OP_UNSUPPORTED` | Bu işlem dış kayan nokta türleri için desteklenmiyor | `extfp_lowering_contract.fbs` |
| `UXB_EXTFP_TYPE_NOT_EXTERNAL` | Tür bir dış kayan nokta türü değil | `extfp_lowering_contract.fbs` |
| `UXB_FLOAT_INTEGER_RANGE` | Ondalık değer tamsayıya dönüştürülemiyor | `interp_value.fbs` |
| `UXB_FOR_DECL_TYPE_CONFLICT` | FOR bildiriminin türü çakışıyor | `semantic_for_decl.fbs` |
| `UXB_LAMBDA_CAPTURE_TYPE` | lambda yakalama türü geçersiz | `semantic_lambda.fbs` |
| `UXB_LAMBDA_RETURN_TYPE` | lambda dönüş türü geçersiz | `semantic_lambda.fbs` |
| `UXB_LAMBDA_SIGNATURE` | lambda imzası geçersiz | `semantic_lambda.fbs` |
| `UXB_LAMBDA_VALUE_USE` | lambda değeri kullanımı geçersiz | `semantic_lambda.fbs` |
| `UXB_LIST_SHIFT_COUNT` | LIST kaydırma sayısı geçersiz | `type_infer_expr.fbs` |
| `UXB_MIXED_STRING_NUMERIC` | Metin ve sayı işlenenleri karıştırılamaz: STR ya da VAL kullanın | `wasm_typed_instructions.fbs` +4 |
| `UXB_NULL_TYPE` | NULL / NOTHING yalnız işaretçi ve nesne türleriyle kullanılabilir | `type_coercion.fbs` |
| `UXB_PARAM_DEFAULT_ARRAY` | dizi parametresinin varsayılan değeri olamaz | `semantic_param_defaults.fbs` |
| `UXB_PARAM_DEFAULT_BYREF` | BYREF parametresinin varsayılan değeri olamaz | `semantic_param_defaults.fbs` |
| `UXB_PARAM_DEFAULT_MISMATCH` | parametre varsayılan türü eşleşmiyor | `semantic_param_defaults.fbs` |
| `UXB_PARAM_DEFAULT_NOT_CONSTANT` | parametre varsayılanı sabit olmalı | `semantic_param_defaults.fbs` |
| `UXB_PARAM_DEFAULT_ORDER` | parametre varsayılanları sonda olmalı | `semantic_param_defaults.fbs` |
| `UXB_PARAM_DEFAULT_OVERLOAD` | parametre varsayılanı aşırı yüklemeyle çakışıyor | `semantic_param_defaults.fbs` |
| `UXB_PRINT_COLLECTION` | kap yazdırılamaz | `iterator_lowering.fbs` |
| `UXB_PRINT_TUPLE_ELEMENT` | PRINT bu TUPLE öğe türünü biçimlendiremiyor | `semantic_tuple.fbs` |
| `UXB_TEXT_SHIFT_COUNT` | metin kaydırma sayısı geçersiz | `type_infer_expr.fbs` |
| `UXB_TUPLE_ARITY` | TUPLE öğe sayısı geçersiz | `semantic_tuple.fbs` |
| `UXB_TUPLE_ELEMENT_TYPE` | TUPLE öğe türü geçersiz | `semantic_tuple.fbs` |
| `UXB_TUPLE_INDEX_CONST` | TUPLE indisi sabit olmalı | `semantic_tuple.fbs` |
| `UXB_TUPLE_READONLY` | TUPLE öğeleri salt okunur | `semantic_tuple.fbs` |
| `UXB_UNKNOWN_TYPE` | Nitelikli ad bir türü göstermiyor | `parser_namespace_nested.fbs` |
| `UXB_WORDOP_INTEGER` | mantıksal sözcük işlemi tamsayı ister | `type_infer_expr.fbs` |

### D.4 Semantic — Anlam denetimi

| Kod | Açıklama | Kaynak |
|---|---|---|
| `UXB_ACCESS_DENIED` | Bu bildirime erişim reddedildi | `parser_nested_class.fbs` +2 |
| `UXB_AMBIGUOUS_MEMBER` | Miras alınan üye belirsiz | `parser_multi_inherit.fbs` |
| `UXB_AMBIGUOUS_SUPER` | SUPER üyesi taban sınıflar arasında belirsiz | `parser_multi_inherit.fbs` |
| `UXB_BASE_CTOR_REQUIRED` | Parametreli taban kurucusu açıkça çağrılmalı | `parser_multi_inherit.fbs` +2 |
| `UXB_CONST_ASSIGNMENT` | CONST değerine atama yapılamaz: sabitler salt okunurdur | `main_output_contract_bridge.fbs` +3 |
| `UXB_CONTRACT_METHOD_UNSUPPORTED` | Bu tür yöntemde sözleşme desteklenmiyor | `semantic_contracts.fbs` |
| `UXB_CONTRACT_OLD_OPERAND` | OLD() işleneni bir parametre ya da değişken olmalı | `semantic_contracts.fbs` |
| `UXB_CONTRACT_OLD_SCALAR_ONLY` | OLD() yalnız tekil (skaler) değerleri destekler | `semantic_contracts.fbs` |
| `UXB_CONTRACT_OLD_SCOPE` | OLD() yalnız ENSURES maddelerinde kullanılabilir | `semantic_contracts.fbs` |
| `UXB_CONTRACT_RESULT_SCOPE` | RESULT yalnız bir FUNCTION'ın ENSURES maddelerinde kullanılabilir | `semantic_contracts.fbs` |
| `UXB_DECLARE_MISSING_DEFINITION` | DECLARE için eşleşen SUB/FUNCTION tanımı yok | `semantic_declare.fbs` |
| `UXB_DIAMOND_NOT_YET` | Bu biçimde ortak tabanlı elmas kalıtım desteklenmiyor | `parser_multi_inherit.fbs` |
| `UXB_DUPLICATE_BASE` | Aynı taban sınıf birden fazla kez kullanılmış | `parser_multi_inherit.fbs` |
| `UXB_FILE_HANDLE_IN_USE` | Dosya kanalı zaten kullanımda | `semantic_file_handle.fbs` |
| `UXB_FILE_NO_FREE_CHANNEL` | Boş dosya kanalı kalmadı | `semantic_file_handle.fbs` |
| `UXB_FOR_DECL_INTERNAL` | FOR bildirimi geçersiz | `semantic_for_decl.fbs` |
| `UXB_FOR_DECL_REDECLARED` | FOR değişkeni yeniden bildirildi | `semantic_for_decl.fbs` |
| `UXB_IFF_ARGUMENT_COUNT` | IFF tam olarak üç argüman ister (koşul, doğru, yanlış) | `error_localization.fbs` +3 |
| `UXB_MI_FIRST_BASE_FIXED` | İlk taban sınıf üyesi bu çözümleme ile yönlendirilemez | `parser_multi_inherit.fbs` |
| `UXB_MI_UNSUPPORTED_MEMBER` | Bu çoklu kalıtım üye biçimi desteklenmiyor | `parser_multi_inherit.fbs` |
| `UXB_NAMESPACE_NAME_CONFLICT` | İç içe ad alanı düzleştirildikten sonra ad çakışması oluşuyor | `parser_namespace_nested.fbs` |
| `UXB_RECORD_RETURN_UNSUPPORTED` | Bu kayıt türünü döndürmek bu yolda desteklenmiyor | `semantic_step3_gate.fbs` |
| `UXB_RESOLUTION_CONFLICT` | Çoklu kalıtım çözümleme yönergeleri çakışıyor | `parser_multi_inherit.fbs` |
| `UXB_RESOLUTION_TARGET_UNKNOWN` | Çoklu kalıtım çözümleme hedefi bilinmiyor ya da miras alınabilir değil | `parser_multi_inherit.fbs` |
| `UXB_SEMANTIC_GATE_FAILED` | Anlamsal kapı başarısız | `main_program_entry.fbs` |
| `UXB_TYPED_PTR_UNSUPPORTED` | PTR TO T türlü işaretçi adım/çözme ABI'si ister, ham PTR bayt tabanlıdır | `semantic_step3_gate.fbs` |

### D.5 CLI — Komut satırı

| Kod | Açıklama | Kaynak |
|---|---|---|
| `CLI_ARG_LIMIT` | Komut satırı argüman listesi çok uzun | `cli_main_bridge.fbs` +1 |
| `CLI_INVALID_DUMP` | Geçersiz --dump değeri (tokens, pp, ast ya da mir) | `cli_verb_dispatch.fbs` |
| `CLI_INVALID_STOP_AFTER` | Geçersiz --stop-after aşaması | `cli_verb_dispatch.fbs` |
| `CLI_INVALID_TARGET` | Geçersiz --target değeri | `cli_verb_dispatch.fbs` |
| `CLI_JSON_OUT_UNSUPPORTED` | Bu fiil JSON raporu üretmez | `cli_verb_dispatch.fbs` |
| `CLI_OPTION_ERROR` | Geçersiz komut satırı seçeneği | `cli_main_bridge.fbs` |
| `CLI_OPTION_REMOVED` | Kaldırılmış komut satırı seçeneği: yeni adı kullanın | `main_cli_bridge_adim41.fbs` +1 |
| `CLI_OUTPUT_CONTRACT` | Çıktı seçeneğinin dosya türü desteklenmiyor | `cli_verb_dispatch.fbs` +2 |
| `CLI_OUTPUT_WRITE_FAIL` | Çıktı dosyası yazılamadı | `cli_help.fbs` |
| `CLI_OUT_NEEDS_VERB` | -o / --out bir fiille kullanılır | `cli_registry_adim41.fbs` +1 |
| `CLI_RESPONSE_FILE_DEPTH_LIMIT` | Argüman dosyaları çok derin iç içe | `cli_response_file.fbs` |
| `CLI_RESPONSE_FILE_EMPTY` | Argüman dosyası adı boş | `cli_response_file.fbs` |
| `CLI_RESPONSE_FILE_ERROR` | Argüman dosyası açılamadı | `cli_main_bridge.fbs` |
| `CLI_RESPONSE_FILE_NOT_FOUND` | Argüman dosyası bulunamadı | `cli_response_file.fbs` |
| `CLI_RESPONSE_FILE_PARSE_FAIL` | Argüman dosyası çözümlenemedi | `cli_response_file.fbs` |
| `CLI_RUN_UNSUPPORTED` | --run yalnız bld ve js fiilleriyle geçerlidir | `cli_registry_adim41.fbs` +1 |
| `CLI_SOURCE_KIND_INVALID` | Geçersiz --source-kind değeri | `main_cli_runtime_helpers.fbs` |
| `CLI_SOURCE_KIND_MISMATCH` | Kaynak dosya uzantısı --source-kind ile uyuşmuyor | `main_cli_runtime_helpers.fbs` |
| `CLI_TARGET_RETIRED` | Hedef emekliye ayrıldı (x86) | `cli_backend_route_close_adim27.fbs` +4 |
| `CLI_UNKNOWN_VERB` | Bilinmeyen komut fiili (liste: uxb hlp) | `cli_verb_dispatch.fbs` |
| `UXB_CLI_DEFINE_INVALID` | Geçersiz -D/--define değeri (AD ya da AD=DEĞER beklenir) | `main_program_entry.fbs` |
| `UXB_CLI_DEPRECATED_ALIAS` | Eskimiş komut satırı takma adı: yeni adı kullanın | `main_program_entry.fbs` |
| `UXB_HEADER_SURFACE_REQUIRES_HEADER` | Başlık yüzeyi bir başlık dosyası ister (.uxbh ya da .uxh) | `main_cli_runtime_helpers.fbs` +1 |
| `UXB_INVALID_DIAG_FORMAT` | --diag-format text ya da json bekler | `main_program_entry.fbs` |
| `UXB_INVALID_ERROR_LIMIT` | --error-limit 1..1000000 aralığında bir tamsayı olmalı | `main_program_entry.fbs` |
| `UXB_NOT_IMPLEMENTED` | Bu seçeneğin henüz uygulaması yok, etkisizdir | `cli_verb_dispatch.fbs` +1 |

### D.6 Parser — Ayrıştırıcı

| Kod | Açıklama | Kaynak |
|---|---|---|
| `UXB_CALL_PAREN_REQUIRED` | Çağrılabilir deyimler parantez ister: Ad(...) kullanın | `main_output_contract_bridge.fbs` +6 |
| `UXB_CASE_PATTERN` | CASE IS tür deseni geçersiz | `parser_stmt_flow.fbs` |
| `UXB_CASE_PATTERN_MIX` | SELECT CASE tür deseni kolları değer kollarıyla karıştırılamaz | `parser_stmt_flow.fbs` |
| `UXB_CASE_PATTERN_SUBJECT` | CASE IS tür deseni bir değişken ya da alan öznesi ister | `parser_stmt_flow.fbs` |
| `UXB_CONTRACT_CLAUSE_POSITION` | Sözleşme maddesi yanlış yerde | `parser_stmt_registry.fbs` +1 |
| `UXB_CONTRACT_INVARIANT_PLACEMENT` | INVARIANT bir CLASS/TYPE sözleşme bölümüne aittir, SUB/FUNCTION gövdesine değil | `parser_stmt_decl_proc.fbs` +1 |
| `UXB_CONTRACT_SYNTAX` | Sözleşme maddesi sözdizimi hatası | `parser_stmt_decl_proc.fbs` |
| `UXB_ERASE_TARGET` | ERASE bir dizi adı ister | `parser_stmt_decl_dim_redim.fbs` |
| `UXB_HEADER_SIDE_EFFECT_NOT_ALLOWED` | Başlık dosyaları yalnız bildirim içerebilir, çalıştırılabilir deyim içeremez | `parser_adim08_error_recovery.fbs` +1 |
| `UXB_INCDEC_STEP` | INC/DEC tek değişken alır ve 1 adımlar: x += n / x -= n kullanın | `parser_stmt_basic.fbs` |
| `UXB_KEYWORD_COMPOUND_ASSIGN` | AND= / OR= / XOR= / MOD= işleç değildir: &= / \|= / ^= / %= kullanın | `parser_stmt_registry.fbs` |
| `UXB_LAMBDA_ARROW` | lambda oku geçersiz | `parser_expr.fbs` |
| `UXB_LITERAL_DUPLICATE_KEY` | sözlük sabitinde anahtar yineleniyor | `parser_expr.fbs` +1 |
| `UXB_MIXIN_SYNTAX` | MIXIN yazımı geçersiz ya da END MIXIN eşleşen MIXIN içermiyor | `parser_multi_inherit.fbs` |
| `UXB_MODIFIER_CONFLICT` | Bildirim niteleyicileri çakışıyor | `parser_modifiers.fbs` |
| `UXB_MODIFIER_NOT_ALLOWED` | Bu niteleyici bu bildirimde kullanılamaz | `parser_modifiers.fbs` |
| `UXB_OLD_TYPE_NAME` | eski tür adına izin verilmiyor | `parser_stmt_dispatch.fbs` |
| `UXB_PARAM_DEFAULT_MEMBER_UNSUPPORTED` | alan varsayılan değeri desteklenmiyor | `parser_stmt_decl_core.fbs` +1 |
| `UXB_PARSER_FAILED` | Ayrıştırma başarısız | `main_program_entry.fbs` |
| `UXB_RESOLUTION_SYNTAX` | Çoklu kalıtım çözümleme yazımı geçersiz | `parser_multi_inherit.fbs` |
| `UXB_SURFACE_PARSER_STATUS_MISSING` | Dil yüzeyi için ayrıştırıcı durumu eksik | `main_program_entry.fbs` +1 |
| `UXB_TYPE_SUFFIX` | tür eki geçersiz | `lexer_readers.fbs` |
| `UXB_USING_BLOCK` | USING tam olarak bir kaynak bildirmeli | `parser_stmt_decl_scope.fbs` |

### D.7 X64 — x64 üretimi

| Kod | Açıklama | Kaynak |
|---|---|---|
| `UXB_CLASS_METHOD_SYMBOL_MISSING` | CLASS yöntem simgesi eksik | `mir_x64_type_class_ffi_emit_helpers.fbs` |
| `UXB_INLINE_GUARD_REQUIRED` | INLINE x64 için preserve/clobber/ABI bilgisi zorunlu | `mir_x64_type_class_ffi_emit_helpers.fbs` +1 |
| `UXB_MIR_X64_ASM_READ_FAILED` | MIR-x64 assembly dosyası okunamadı | `main_program_entry_part2.fbs` |
| `UXB_MIR_X64_BUILD_FAILED` | MIR-x64 native derleme başarısız | `main_program_entry_part2.fbs` |
| `UXB_MIR_X64_CODEGEN_FAILED` | MIR-x64 kod üretimi başarısız | `main_program_entry_part2.fbs` |
| `UXB_MIR_X64_EMIT_FAILED` | MIR-x64 kod üretimi başarısız | `main_program_entry_part2.fbs` |
| `UXB_MIR_X64_OPCODE_EMITTER_MISSING` | Bu MIR komutu için x64 üreticisi yok | `mir_x64_emit_registry_adim13.fbs` +1 |
| `UXB_OBJECT_RUNTIME_SYMBOL_MISSING` | Nesne çalışma zamanı simgesi eksik | `mir_x64_type_class_ffi_emit_helpers.fbs` |
| `UXB_TYPE_FIELD_OFFSET_MISSING` | TYPE alan konum bilgisi eksik | `mir_x64_type_class_ffi_emit_helpers.fbs` |
| `UXB_X64_AST_EMIT_FAILED` | AST-x64 kod üretimi başarısız | `main_program_entry_part2.fbs` |
| `UXB_X64_AST_MIR_ASM_DIFF` | AST-x64 ile MIR-x64 assembly çıktıları farklı | `main_program_entry_part2.fbs` |
| `UXB_X64_AST_MIR_COMPARE_FAILED` | AST-x64 ile MIR-x64 karşılaştırması başarısız | `main_program_entry_part2.fbs` |
| `UXB_X64_AST_WRITE_FAILED` | AST-x64 assembly dosyası yazılamadı | `main_program_entry_part2.fbs` |
| `UXB_X64_BOTH_AST_EMIT_FAILED` | İki motorlu derlemede AST kod üretimi başarısız | `main_program_entry_part2.fbs` |
| `UXB_X64_BOTH_AST_WRITE_FAILED` | İki motorlu derlemede AST assembly yazılamadı | `main_program_entry_part2.fbs` |
| `UXB_X64_BOTH_COMPARE_ERROR` | İki motor karşılaştırma hatası | `main_program_entry_part2.fbs` |
| `UXB_X64_BOTH_EXECUTION_DIFF` | İki native motor farklı program çıktısı üretti | `main_program_entry_part2.fbs` |
| `UXB_X64_BOTH_MIR_ASM_READ_FAILED` | İki motorlu derleme için MIR assembly okunamadı | `main_program_entry_part2.fbs` |
| `UXB_X64_BUILD_FAILED` | x64 native derleme başarısız | `main_program_entry_part2.fbs` |
| `UXB_X64_CODEGEN_FAILED` | x64 kod üretimi başarısız | `main_program_entry_part2.fbs` |
| `UXB_X64_CODEGEN_WRITE_FAILED` | x64 assembly dosyası yazılamadı | `main_program_entry_part2.fbs` |
| `X64_VAR_MAPPING_CAPACITY_EXCEEDED` | x64 değişken eşleme kapasitesi aşıldı | `var_mapping.fbs` |

### D.8 Report — Rapor yazma

| Kod | Açıklama | Kaynak |
|---|---|---|
| `UXB_ARTIFACT_ENUMS_JSON_MISSING` | ENUM JSON çıktısı eksik | `main_output_contract_bridge.fbs` |
| `UXB_ARTIFACT_LAYOUTS_JSON_MISSING` | Yerleşim JSON çıktısı eksik | `main_output_contract_bridge.fbs` |
| `UXB_ARTIFACT_SEMANTIC_JSON_MISSING` | Anlamsal JSON çıktısı eksik | `main_output_contract_bridge.fbs` |
| `UXB_ARTIFACT_TYPES_JSON_MISSING` | Türler JSON çıktısı eksik | `main_output_contract_bridge.fbs` |
| `UXB_DIAGNOSTIC_LOG_WRITE_FAILED` | Tanı günlük dosyası yazılamadı | — |
| `UXB_MIR_X64_REPORT_WRITE_FAILED` | MIR-x64 raporu yazılamadı | `main_program_entry_part2.fbs` |
| `UXB_PARSE_REPORT_WRITE_FAILED` | Ayrıştırma hata raporu yazılamadı | `main_program_entry.fbs` |
| `UXB_PARSE_REPORT_WRITTEN` | Ayrıntılı ayrıştırma hataları yazıldı | `main_program_entry.fbs` |
| `UXB_X64_AST_REPORT_WRITE_FAILED` | AST-x64 raporu yazılamadı | `main_program_entry_part2.fbs` |
| `UXB_X64_BUILD_MANIFEST_WRITE_FAILED` | Native derleme manifesti yazılamadı | `main_program_entry_part2.fbs` |

### D.9 FFI — Dış işlev çağrısı

| Kod | Açıklama | Kaynak |
|---|---|---|
| `FFI_CALL_CONV_ERROR` | Desteklenmeyen çağırma kuralı | `ffi_signature_binding.fbs` |
| `FFI_CONTRACT_ERROR` | Geçersiz FFI çağrı sözleşmesi | `ffi_registry.fbs` |
| `FFI_NATIVE_ONLY_UNSUPPORTED_ON_JS` | Yerel FFI çağrısı JS hedefinde kullanılamaz | `ffi_registry.fbs` |
| `FFI_NATIVE_ONLY_UNSUPPORTED_ON_WASM` | Yerel FFI çağrısı WASM hedefinde kullanılamaz | `ffi_registry.fbs` |
| `FFI_SIGNATURE_ERROR` | FFI imzasında bilinmeyen tür | `ffi_signature_binding.fbs` |
| `INTEROP_LANGUAGE_ERROR` | Desteklenmeyen içe aktarma dili | `interop_manifest_policy_adim15.fbs` +1 |
| `UXB_FFI_ARGUMENT_TYPE_LIST` | CALL(DLL/API) argüman tür listesinde bilinmeyen simge var | `ffi_call_backend.fbs` +2 |
| `UXB_FFI_TARGET_SYMBOL_MISSING` | FFI hedef simgesi eksik | `mir_x64_type_class_ffi_emit_helpers.fbs` |
| `UXB_FFI_X64_EMIT_FAILED` | FFI x64 kod üretimi başarısız | `main_program_entry_part2.fbs` |

### D.10 Include — Dosya içerme

| Kod | Açıklama | Kaynak |
|---|---|---|
| `INCLUDE_UNSAFE_PATH` | Güvenli olmayan ekleme (include) yolu | `interop_manifest_policy_adim15.fbs` +1 |
| `LEX_INCLUDE_CYCLE` | Döngüsel ekleme (include) | `preprocess_engine.fbs` |
| `LEX_INCLUDE_DEPTH` | Ekleme (include) derinliği aşıldı | `preprocess_engine.fbs` |
| `LEX_INCLUDE_FAILED` | Ekleme (include) başarısız | `preprocess_engine.fbs` |
| `LEX_INCLUDE_UNSUPPORTED_EXTENSION` | Desteklenmeyen ekleme dosyası uzantısı | `preprocess_engine.fbs` |
| `LEX_INCLUDE_UNSUPPORTED_SOURCE` | Desteklenmeyen ekleme kaynağı | `preprocess_engine.fbs` |
| `LEX_UNSAFE_INCLUDE_PATH` | Güvenli olmayan ekleme (include) yolu | `preprocess_engine.fbs` |
| `UXB_IMPORT_ARTIFACT_FAILED` | IMPORT çıktısı üretilemedi | `main_program_entry_part2.fbs` |
| `UXB_IMPORT_RESOLVE_FAILED` | IMPORT çözülemedi | `main_program_entry_part2.fbs` |

### D.11 Task — Görev ve kilit

| Kod | Açıklama | Kaynak |
|---|---|---|
| `LOCK_DEADLOCK` | Kilitlenme: kilidi tutan görev bu görevi bekliyor | `mir_interp_task.fbs` +3 |
| `SELF_DEADLOCK` | Kendini kilitleme: bu görev kilidi zaten tutuyor | `mir_interp_task.fbs` +3 |
| `TASK_WAIT_CYCLE` | Görevler birbirini bekliyor | `mir_interp_task.fbs` +2 |
| `UXB_TASK_ARG` | görev argümanı geçersiz | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_TASK_FAILED` | görev başarısız | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_TASK_NULL` | görev boş | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_TASK_OP` | görev işlemi geçersiz | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_TASK_SPAWN` | görev başlatılamadı | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_TASK_UNREAD_ERROR` | görev hatası okunmadı | `js_runtime_embedded_generated.fbs` +1 |

### D.12 Interpreter — Yorumlayıcı

| Kod | Açıklama | Kaynak |
|---|---|---|
| `AST_INTERP_STRING_ARG_INVALID` | Metin işlevine geçersiz argüman | `ast_interp_expr.fbs` |
| `AST_INTERP_UNKNOWN_FUNCTION` | AST yorumlayıcısında bilinmeyen işlev | `ast_interp_call.fbs` |
| `UXB_AST_INTERPRETER_FAILED` | AST yorumlayıcısı başarısız | `main_program_entry_part2.fbs` |
| `UXB_DATA_TARGET_UNSUPPORTED` | READ hedefi desteklenmiyor | `exec_stmt_memory_core.fbs` |
| `UXB_EXECUTION_SUCCEEDED` | Yürütme başarıyla tamamlandı | `main_program_entry_part2.fbs` |
| `UXB_INTERPRETER_COMPARE_MISMATCH` | AST ve MIR yorumlayıcılarının gözlenebilir çıktıları farklı | `main_output_contract_bridge.fbs` +1 |
| `UXB_MIR_INTERPRETER_FAILED` | MIR yorumlayıcısı başarısız | `main_program_entry_part2.fbs` |

### D.13 Path — Dosya yolu

| Kod | Açıklama | Kaynak |
|---|---|---|
| `SAFE_PATHS_OFF_PROGRAMMER_RESPONSIBLE` | Güvenli yollar kapalı: bu yolun sorumluluğu programcıda | `preprocess_path_policy.fbs` |
| `SAFE_PATH_BLOCKED` | Yol güvenli yol kuralıyla engellendi | `preprocess_path_policy.fbs` |
| `UXB_RUN_ARTIFACT_MISSING` | Üretilen program dosyası bulunamadı | `main_program_entry.fbs` +1 |
| `UXB_SOURCE_LOAD_FAILED` | Kaynak dosya yüklenemedi | `main_program_entry.fbs` |
| `UXB_TOOLCHAIN_PATH` | Araç zinciri ya da çalışma zamanı klasörü bulunamadı | `cli_registry_adim41.fbs` +1 |

### D.14 MIR — MIR

| Kod | Açıklama | Kaynak |
|---|---|---|
| `MIR_ROUTE_MISSING` | Bilinmeyen kanonik MIR işlem kodu | `semantic_to_canonical_mir_bridge.fbs` |
| `UXB_MIR_BUILD_FAILED` | MIR üretimi başarısız | `main_program_entry.fbs` |
| `UXB_MIR_CANONICAL_BRIDGE_FAILED` | Kanonik MIR köprüsü başarısız | `main_program_entry_part2.fbs` |
| `UXB_MIR_NOT_READY` | MIR bu adım için hazır değil | `main_program_entry_part2.fbs` |
| `UXB_MIR_OPTIMIZE_FAILED` | MIR iyileştirmesi başarısız | `main_program_entry.fbs` |

### D.15 LibraryType — Kütüphane türü

| Kod | Açıklama | Kaynak |
|---|---|---|
| `UXB_LIBTYPE_PROVIDER_MISSING` | Kütüphane tipi sağlayıcısı eksik | `mir_interp_library_type.fbs` +1 |
| `UXB_LIBTYPE_PROVIDER_OPERATION_UNAVAILABLE` | Kütüphane tipi sağlayıcısı bu işlemi desteklemiyor | `mir_interp_library_type.fbs` +1 |
| `UXB_LIBTYPE_PROVIDER_TYPE_MISMATCH` | Kütüphane tipi sağlayıcısı bu tipi desteklemiyor | `mir_interp_library_type.fbs` +1 |
| `UXB_LIBTYPE_PROVIDER_UNAVAILABLE` | Çalıştırma hedefi için kütüphane tipi sağlayıcısı kullanılamıyor | `main_output_contract_bridge.fbs` +1 |

### D.16 Backend — Arka uç

| Kod | Açıklama | Kaynak |
|---|---|---|
| `UXB_BACKEND_NATIVE_ONLY` | Bu özellik yalnız native arka uçta var | `backend_diagnostic_json_adim16.fbs` |
| `UXB_CLASS_VIRTUAL_DISPATCH_PENDING` | CLASS sanal çağrı dağıtımı bu arka uçta yok | `type_class_ffi_backend_contract.fbs` |
| `UXB_NATIVE_ONLY_TARGET` | Bu program yalnız native olan bir özellik kullanıyor, bu arka uca derlenemez | `backend_native_only_diagnostics_adim15.fbs` |
| `UXB_TCFFI_SURFACE_UNKNOWN` | Bilinmeyen TYPE/CLASS/FFI arka uç yüzeyi | `type_class_ffi_backend_contract.fbs` |

### D.17 Lexer — Sözcükleyici

| Kod | Açıklama | Kaynak |
|---|---|---|
| `UXB_BLOCK_COMMENT_UNTERMINATED` | sonlandırılmamış blok yorumu | `lexer_driver.fbs` |
| `UXB_LEXER_DIAGNOSTICS` | Sözcük çözümleyici hata bildirdi | `main_program_entry.fbs` |
| `UXB_LEXER_NUMERIC_LITERAL_GATE_FAIL` | Geçersiz sayı sabitleri bulundu | `main_program_entry.fbs` +1 |

### D.18 JS — JavaScript üretimi

| Kod | Açıklama | Kaynak |
|---|---|---|
| `UXB_JS_BUILTIN_UNSUPPORTED` | Yerleşik işlev JavaScript çalışma zamanında yok | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_JS_NATIVE_MEMORY_UNAVAILABLE` | Native bellek işlemleri JavaScript'te yok | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_JS_OPCODE_UNSUPPORTED` | MIR komutu JavaScript arka ucunda desteklenmiyor | `backend_web_coverage_gate_adim26.fbs` |

### D.19 WAT — WebAssembly üretimi

| Kod | Açıklama | Kaynak |
|---|---|---|
| `UXB_WASM_CALL_TARGET_UNBOUND` | Çağrı hedefi için WASM işlevi ya da ana makine uygulaması yok | `wasm_instr_emit.fbs` +1 |
| `UXB_WASM_OPCODE_UNSUPPORTED` | MIR komutu WASM arka ucunda desteklenmiyor | `backend_web_coverage_gate_adim26.fbs` +3 |
| `UXB_WASM_ROTATE_WIDTH_UNSUPPORTED` | Döndürme genişliği WASM arka ucunda desteklenmiyor | `wasm_instr_emit.fbs` |

### D.20 Browser — Tarayıcı

| Kod | Açıklama | Kaynak |
|---|---|---|
| `UXB_BROWSER_DOM_REQUIRED` | Bu işlem tarayıcı DOM'u ister | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_CANVAS2D_UNAVAILABLE` | Canvas 2D yok | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_WEB_OPCODE_UNSUPPORTED` | MIR komutu web arka uçlarında desteklenmiyor | `backend_web_coverage_gate_adim26.fbs` |

### D.21 Layout — Bellek yerleşimi

| Kod | Açıklama | Kaynak |
|---|---|---|
| `UXB_OFFSETOF_METADATA_REQUIRED` | OFFSETOF yerleşim üst verisi ister | `js_runtime_embedded_generated.fbs` +1 |
| `UXB_SIZEOF_LAYOUT_MISSING` | SIZEOF yerleşim bilgisi eksik | `js_runtime_embedded_generated.fbs` +1 |

### D.22 I18N — İleti dili

| Kod | Açıklama | Kaynak |
|---|---|---|
| `UXB_I18N_LANG_UNSUPPORTED` | Desteklenmeyen ileti dili istendi, İngilizce kullanılıyor | `main_program_entry.fbs` |

### D.23 General — Genel

| Kod | Açıklama | Kaynak |
|---|---|---|
| `UXB_SESSION_STARTED` | uXBasic çalıştırıldı | `main_program_entry.fbs` |

### D.24 Internal — Derleyici içi

| Kod | Açıklama | Kaynak |
|---|---|---|
| `UXB_CONTRACT_INTERNAL` | İç sözleşme indirgeme hatası | `semantic_contracts.fbs` |

### D.25 BIG — Büyük sayı

| Kod | Açıklama | Kaynak |
|---|---|---|
| `UXB_BIG_RUNTIME_REQUIRED` | BIG sayılar BIG çalışma zamanını ister | `js_runtime_embedded_generated.fbs` +1 |

### D.26 Test — Test denetimi

| Kod | Açıklama | Kaynak |
|---|---|---|
| `UXB_GATE_SCRIPT_MISSING` | Kapı betiği bulunamadı | `main_program_entry.fbs` |

### D.27 WASM — WebAssembly üretimi

| Kod | Açıklama | Kaynak |
|---|---|---|
| `UXB_WASM_BIG_RUNTIME_REQUIRED` | büyük sayı çalışma zamanı gerekli | `wasm_typed_instructions.fbs` |

## Ek E. Katalog dışında kalan tanı kodları

Aşağıdaki kodlar derleyicinin kaynağında kullanılır, fakat hata kataloğunda ayrı satırları yoktur. Bu nedenle iletileri tek dilde görünebilir. Açıklamalar kodların kullanıldığı yerlerden çıkarılmıştır.

| Kod | Açıklama | Kaynak |
|---|---|---|
| `PARSER_DIAGNOSTIC` | Ayrıştırıcının genel tanı kodu; özel kod iletinin içindedir | `parser_adim08_json_export.fbs` +1 |
| `PARSER_STMT_FAIL` | Deyim çözümlenemedi; eksik ya da yanlış yerde bir öge var | `parser_stmt_dispatch.fbs` |
| `LEXER_DIAGNOSTIC` | Sözcükleyicinin genel tanı kodu | `lexer_diagnostic_bridge_adim16.fbs` |
| `LEX_UNTERMINATED_STRING` | Metin değişmezinin kapanış tırnağı yok | `lexer_readers.fbs` |
| `LEX_INVALID_NUMBER` | Taban önekinden sonra rakam yok | `lexer_readers.fbs` |
| `LEX_UNKNOWN_CHAR` | Dilde tanımlı olmayan karakter | `lexer_readers.fbs` |
| `LEX_PREPROCESS_FAILED` | Sözcükleyiciye gelen metin önişlemciden hatayla çıktı | `lexer_driver.fbs` |
| `CLI_MISSING_OPTION_VALUE` | Değer isteyen seçeneğe değer verilmedi | `cli_main_bridge.fbs` |
| `CLI_WASM_OUT_REQUIRED` | --emit-wasm seçeneği --wasm-out ile çıktı dosyası ister | `cli_verb_dispatch.fbs` |
| `CLI_PROGRAM_OUTPUT_REQUIRES_RUN` | Program çıktısı raporu, programı çalıştıran bir komut ister | `cli_verb_dispatch.fbs` |
| `CLI_ROUTE_OPTION_MISMATCH` | Seçenek, seçilen komutun izlediği yolda kullanılamaz | `cli_verb_dispatch.fbs` |
| `PREPROCESSOR_UNKNOWN_COMMAND` | Bilinmeyen önişlemci komutu | `preprocess_parser.fbs` |
| `PREPROCESSOR_INCLUDE_MISSING_PATH` | %%INCLUDE yönergesinde dosya yolu yok | `preprocess_parser.fbs` |
| `PREPROCESSOR_LOCK_META_MISSING_KEY` | Kilitlenecek meta değerin adı yok | `preprocess_parser.fbs` |
| `PREPROCESSOR_EVAL_SYNTAX` | %%EVAL yazımı hatalı; biçim: %%EVAL AD = DEĞER | `preprocess_engine.fbs` |
| `PREPROCESSOR_EVAL_EXPRESSION_INVALID` | %%EVAL ifadesi tamsayı aritmetiği olmalı | `preprocess_engine.fbs` |
| `PREPROCESSOR_LOOP_NESTING_LIMIT` | Önişlemci döngüleri izin verilenden derin iç içe | `preprocess_engine.fbs` |
| `PREPROCESSOR_FOR_ITERATION_LIMIT` | Önişlemci FOR döngüsü yineleme sınırını aştı | `preprocess_engine.fbs` |
| `PREPROCESSOR_REPEAT_ITERATION_LIMIT` | Önişlemci REPEAT döngüsü yineleme sınırını aştı | `preprocess_engine.fbs` |
| `PREPROCESSOR_REPEAT_COUNT_NEGATIVE` | Önişlemci REPEAT sayısı negatif | `preprocess_engine.fbs` |
| `PREPROCESSOR_REPEAT_NOT_CLOSED` | Önişlemci REPEAT bloğu kapatılmadı | `preprocess_engine.fbs` |
| `PREPROCESSOR_CONFIG_FILE_NOT_FOUND` | Önişlemci yapılandırma dosyası bulunamadı | `preprocess_engine.fbs` |
| `PREPROCESSOR_POST_SYNTAX` | %%POST yazımı hatalı; biçim: %%POST komut [değerler] | `preprocess_engine.fbs` |
| `PREPROCESSOR_TEMPLATE_PARAM_SYNTAX` | %%TEMPLATE_PARAM yazımı hatalı; biçim: ad anahtar = değer | `preprocess_engine.fbs` |
| `PREPROCESSOR_TEMPLATE_APPLY_SYNTAX` | %%TEMPLATE_APPLY yazımı hatalı; biçim: ad TO "dosya" | `preprocess_engine.fbs` |
| `PREPROCESSOR_PATCH_DIRECTIVE_OUTSIDE_BLOCK` | Yama yönergesi yama bloğunun dışında | `preprocess_engine.fbs` |
| `PREPROCESSOR_PATCH_FILE_SYNTAX` | Yama bloğunda dosya yönergesinin yazımı hatalı | `uxb_browser_artifact_adim14.fbs` |
| `PREPROCESSOR_PATCH_REPLACE_SYNTAX` | Yama bloğunda değiştirme yönergesinin yazımı hatalı | `uxb_browser_artifact_adim14.fbs` |
| `PREPROCESSOR_PATCH_TEXT_SYNTAX` | Yama bloğunda metin yönergesinin yazımı hatalı | `uxb_browser_artifact_adim14.fbs` |
| `PREPROCESSOR_PATCH_UNKNOWN_LINE` | Yama bloğunda tanınmayan satır | `uxb_browser_artifact_adim14.fbs` |
| `PREPROCESSOR_PATCH_UNKNOWN_DIRECTIVE` | Yama bloğunda bilinmeyen yönerge | `uxb_browser_artifact_adim14.fbs` |
| `PREPROCESSOR_PATCH_TARGET_UNSAFE` | Yamanın hedef yolu izin verilen alanın dışında | `uxb_browser_artifact_adim14.fbs` |
| `PREPROCESSOR_PATCH_TARGET_MISSING` | Yamanın hedef dosyası yok | `uxb_browser_artifact_adim14.fbs` |
| `PREPROCESSOR_PATCH_TARGET_LIMIT` | Yama bloğunda hedef sayısı sınırı aşıldı | `uxb_browser_artifact_adim14.fbs` |
| `PREPROCESSOR_BRIDGE_NESTED` | Köprü bloğu başka bir köprü bloğunun içinde | `preprocess_engine.fbs` |
| `PREPROCESSOR_BRIDGE_FIELD_WITHOUT_BEGIN` | Köprü alanı %%BRIDGE_BEGIN dışında | `preprocess_engine.fbs` |
| `PREPROCESSOR_BRIDGE_FIELD_EMPTY` | Köprü alanının değeri boş | `preprocess_engine.fbs` |
| `PREPROCESSOR_BRIDGE_PORT_INVALID` | Köprü bağlantı noktası geçersiz | `preprocess_engine.fbs` |
| `PREPROCESSOR_BRIDGE_INCOMPLETE` | Köprü bloğunda HOST, PORT, TRANSPORT ya da PROTOCOL eksik | `preprocess_engine.fbs` |
| `PREPROCESSOR_BRIDGE_END_WITHOUT_BEGIN` | %%BRIDGE_END için başlangıç yok | `preprocess_engine.fbs` |
| `PREPROCESSOR_BRIDGE_WITHOUT_END` | Köprü bloğu kapatılmadı | `preprocess_engine.fbs` |
| `WAT_IMPORT_BINDING_MISSING` | WebAssembly içe aktarma bağlaması eksik | `preprocess_engine.fbs` |
| `UXB_TUPLE_TYPE_MISSING` | Ayraçlı dizi (a, b) hedef türü bilinmeden kullanıldı | `mir_lower_expr.fbs` |

`UXB_<AŞAMA>_FAILED` biçimindeki genel kodların bir bölümü de katalogda bulunmaz. Derleyici bu adları çalışma anında aşama adından kurar; örneğin önişlemci hatasında `UXB_PREPROCESSOR_FAILED` oluşur.

## Ek F. Hata okuyucunun kaynak metni

Betik `tools/diagnostics/uxb_hata_oku.py` konumundadır. Kaynak metni, okunabilmesi ve başka bir projeye uyarlanabilmesi için aşağıda verilmiştir. Kullanımda her zaman proje klasöründeki dosya esas alınır.

```python
#!/usr/bin/env python3
"""uXBasic hata okuyucu: derleme çıktısını ve test kanıtını okuyup hatayı Türkçe açıklar.

Kullanım (proje kökünden):
  python tools/diagnostics/uxb_hata_oku.py                       build altındaki en yeni koşuyu açıklar
  python tools/diagnostics/uxb_hata_oku.py yuva build/son        belirli bir koşuyu açıklar
  python tools/diagnostics/uxb_hata_oku.py derle prog.uxb        programı derler ve sonucu açıklar
  python tools/diagnostics/uxb_hata_oku.py kod UXB_DIV_ZERO      bir hata kodunu açıklar
  python tools/diagnostics/uxb_hata_oku.py ara "metin"           katalogda metin arar
  python tools/diagnostics/uxb_hata_oku.py liste [--markdown]    bütün kodları listeler
  python tools/diagnostics/uxb_hata_oku.py test <klasör>         düşen testleri sınıflandırır
  python tools/diagnostics/uxb_hata_oku.py karsilastir <eski> <yeni>   iki test koşusunu karşılaştırır

Çıkış kodu: 0 hata yok, 1 hata bulundu, 2 kullanım ya da okuma hatası.
Yalnız standart Python kitaplığını kullanır; hiçbir proje dosyasını değiştirmez.
Hata iletileri i18n/hata_katalogu.csv dosyasından okunur (tek kaynak).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
KATALOG = KOK / "i18n" / "hata_katalogu.csv"
KAYNAK_UZANTI = r"(?:uxb|bas|uxbh|uxh|bi)"

CIKIS = {
    0: "başarı", 1: "ayrıştırma ya da anlam hatası",
    2: "yapılandırma, kaynak dosya, önişlemci ya da sözcükleyici hatası",
    3: "dış kod birlikte çalışma hatası", 4: "dış kod birlikte çalışma hatası",
    5: "AST yorumlayıcı hatası", 6: "x64 assembly üretimi hatası", 7: "NASM ya da rapor yazma hatası",
    8: "ara rapor üretimi hatası", 9: "ara rapor üretimi hatası", 10: "ara rapor üretimi hatası",
    11: "MIR kurma hatası", 12: "MIR iyileştirme hatası", 13: "MIR yorumlayıcı hatası",
    14: "x64 derleme ya da AST raporu hatası", 15: "koşu raporu yazılamadı", 16: "MIR raporu yazılamadı",
    17: "AST sözleşme hatası", 18: "MIR doğrulama hatası", 19: "x64 üretim politikası hatası",
    20: "bilinmeyen ya da geçersiz komut satırı seçeneği", 21: "genişletilmiş kayan nokta kitaplığı eksik",
    22: "çıktı ya da günlük yazılamadı", 23: "web arka ucu hatası", 24: "hizmet denetimi hatası",
    25: "iki yorumlayıcının sonuçları farklı", 26: "x64 karşılaştırma hatası", 27: "kapanış denetimi hatası",
    28: "tanı ya da kaynak eşleme denetimi hatası", 30: "kaldırılmış ya da desteklenmeyen seçenek",
}
# Katalog sınıfı -> (aşama, öneri, bakılacak dosya)
SINIF = {
    "CLI": ("Komut satırı", "Komutu ve seçenek adlarını denetleyin; `uxb hlp <fiil>` geçerli seçenekleri gösterir.", "terminal iletisi"),
    "Path": ("Dosya yolu", "Dosyanın varlığını, yolun yazımını ve erişim iznini denetleyin.", "json/run_manifest.json"),
    "Include": ("Dosya içerme", "INCLUDE satırındaki göreli yolu ve dosya uzantısını denetleyin.", "json/frontend/preprocess/preprocessed.uxb"),
    "Preprocessor": ("Önişlemci", "%% ile başlayan yönergenin yazımını ve blok sonunu denetleyin.", "json/frontend/preprocess/preprocessed.uxb"),
    "Lexer": ("Sözcükleyici", "Kapanmamış tırnak, hatalı sayı ya da tanınmayan karakter arayın.", "json/frontend/lexer/lexer_diagnostics.json"),
    "Parser": ("Ayrıştırıcı", "Gösterilen satırda eksik ayraç, sözcük ya da blok sonu arayın.", "logs/parse_errors.txt"),
    "AST": ("Söz dizimi ağacı", "Kullanılan yapının bu hedefte desteklenip desteklenmediğini denetleyin.", "json/frontend/parser/ast.json"),
    "Semantic": ("Anlam denetimi", "Adın tanımını, görünürlüğünü ve kullanım kuralını denetleyin.", "json/semantic/symbols.json"),
    "Type": ("Tür denetimi", "Değişkenin bildirilen türünü ve verilen değerin türünü karşılaştırın.", "json/semantic/symbols.json"),
    "Layout": ("Bellek yerleşimi", "Kayıt türünün alanlarını denetleyin.", "json/semantic/layouts.json"),
    "LibraryType": ("Kütüphane türü", "Kütüphane türünün seçilen hedefte desteklenip desteklenmediğini denetleyin.", "json/runtime/runtime_route_matrix.json"),
    "MIR": ("MIR", "Hatayı veren yapıyı küçük bir programa indirip yeniden deneyin.", "json/mir/mir_verify_semantic.json"),
    "Interpreter": ("Yorumlayıcı", "İletide belirtilen satırdaki işlemi ve değişken değerlerini denetleyin.", "json/execution/"),
    "Runtime": ("Çalışma zamanı", "Program derlenmiş, çalışırken durmuştur; sıfıra bölme, dizi sınırı, dosya ve değer aralığı denetlenir.", "json/execution/"),
    "Task": ("Görev ve kilit", "Görevlerin birbirini beklemesini ve kilitlerin bırakılmasını denetleyin.", "json/execution/"),
    "BIG": ("Büyük sayı", "Büyük sayı kitaplığının ve kullanılan türün desteğini denetleyin.", "json/execution/"),
    "Backend": ("Arka uç", "Yapının seçilen hedefte desteklenip desteklenmediğini denetleyin.", "json/backend/backend_matrix.json"),
    "X64": ("x64 üretimi", "Assembly ve bağlama iletilerini okuyun.", "exe/x64_build/build_all.stderr.txt"),
    "JS": ("JavaScript üretimi", "Kullanılan özelliğin JavaScript hedefindeki desteğini denetleyin.", "json/backend/js/report.json"),
    "WAT": ("WebAssembly üretimi", "Kullanılan özelliğin WebAssembly hedefindeki desteğini denetleyin.", "json/backend/wasm/report.json"),
    "WASM": ("WebAssembly üretimi", "Kullanılan özelliğin WebAssembly hedefindeki desteğini denetleyin.", "json/backend/wasm/report.json"),
    "Browser": ("Tarayıcı", "Özelliğin tarayıcı ortamı gerektirip gerektirmediğini denetleyin.", "web/browser/"),
    "FFI": ("Dış işlev çağrısı", "DLL adını, işlev adını ve bağımsız değişken türlerini denetleyin.", "json/build/active_bind_plan.json"),
    "Report": ("Rapor yazma", "Çıktı klasörünün yazılabilir olduğunu ve diskte yer bulunduğunu denetleyin.", "logs/"),
    "I18N": ("İleti dili", "Dil seçeneği olarak tr ya da en kullanın.", "terminal iletisi"),
    "Test": ("Test denetimi", "Test koşucusunun günlüğünü inceleyin.", "summary.json"),
    "Internal": ("Derleyici içi", "Hata programda olmayabilir; en küçük örnekle birlikte bildirin.", "logs/"),
    "General": ("Genel", "İletinin seviyesini denetleyin; bilgi kaydı olabilir.", "logs/"),
}
# Kaynakta kullanılan, katalogda ayrı satırı olmayan kodlar (yalnız bu aracın açıklaması; ileti yine esastır).
KATALOG_DISI = {
    "PARSER_DIAGNOSTIC": "Ayrıştırıcının genel tanı kodu; özel kod iletinin içindedir",
    "PARSER_STMT_FAIL": "Deyim çözümlenemedi; eksik ya da yanlış yerde bir öge var",
    "LEXER_DIAGNOSTIC": "Sözcükleyicinin genel tanı kodu",
    "LEX_UNTERMINATED_STRING": "Metin değişmezinin kapanış tırnağı yok",
    "LEX_INVALID_NUMBER": "Taban önekinden sonra rakam yok",
    "LEX_UNKNOWN_CHAR": "Dilde tanımlı olmayan karakter",
    "LEX_PREPROCESS_FAILED": "Sözcükleyiciye gelen metin önişlemciden hatayla çıktı",
    "CLI_MISSING_OPTION_VALUE": "Değer isteyen seçeneğe değer verilmedi",
    "CLI_WASM_OUT_REQUIRED": "--emit-wasm seçeneği --wasm-out ile çıktı dosyası ister",
    "CLI_PROGRAM_OUTPUT_REQUIRES_RUN": "Program çıktısı raporu, programı çalıştıran bir komut ister",
    "CLI_ROUTE_OPTION_MISMATCH": "Seçenek, seçilen komutun izlediği yolda kullanılamaz",
    "PREPROCESSOR_UNKNOWN_COMMAND": "Bilinmeyen önişlemci komutu",
    "PREPROCESSOR_INCLUDE_MISSING_PATH": "%%INCLUDE yönergesinde dosya yolu yok",
    "PREPROCESSOR_LOCK_META_MISSING_KEY": "Kilitlenecek meta değerin adı yok",
    "PREPROCESSOR_EVAL_SYNTAX": "%%EVAL yazımı hatalı; biçim: %%EVAL AD = DEĞER",
    "PREPROCESSOR_EVAL_EXPRESSION_INVALID": "%%EVAL ifadesi tamsayı aritmetiği olmalı",
    "PREPROCESSOR_LOOP_NESTING_LIMIT": "Önişlemci döngüleri izin verilenden derin iç içe",
    "PREPROCESSOR_FOR_ITERATION_LIMIT": "Önişlemci FOR döngüsü yineleme sınırını aştı",
    "PREPROCESSOR_REPEAT_ITERATION_LIMIT": "Önişlemci REPEAT döngüsü yineleme sınırını aştı",
    "PREPROCESSOR_REPEAT_COUNT_NEGATIVE": "Önişlemci REPEAT sayısı negatif",
    "PREPROCESSOR_REPEAT_NOT_CLOSED": "Önişlemci REPEAT bloğu kapatılmadı",
    "PREPROCESSOR_CONFIG_FILE_NOT_FOUND": "Önişlemci yapılandırma dosyası bulunamadı",
    "PREPROCESSOR_POST_SYNTAX": "%%POST yazımı hatalı; biçim: %%POST komut [değerler]",
    "PREPROCESSOR_TEMPLATE_PARAM_SYNTAX": "%%TEMPLATE_PARAM yazımı hatalı; biçim: ad anahtar = değer",
    "PREPROCESSOR_TEMPLATE_APPLY_SYNTAX": "%%TEMPLATE_APPLY yazımı hatalı; biçim: ad TO \"dosya\"",
    "PREPROCESSOR_PATCH_DIRECTIVE_OUTSIDE_BLOCK": "Yama yönergesi yama bloğunun dışında",
    "PREPROCESSOR_PATCH_FILE_SYNTAX": "Yama bloğunda dosya yönergesinin yazımı hatalı",
    "PREPROCESSOR_PATCH_REPLACE_SYNTAX": "Yama bloğunda değiştirme yönergesinin yazımı hatalı",
    "PREPROCESSOR_PATCH_TEXT_SYNTAX": "Yama bloğunda metin yönergesinin yazımı hatalı",
    "PREPROCESSOR_PATCH_UNKNOWN_LINE": "Yama bloğunda tanınmayan satır",
    "PREPROCESSOR_PATCH_UNKNOWN_DIRECTIVE": "Yama bloğunda bilinmeyen yönerge",
    "PREPROCESSOR_PATCH_TARGET_UNSAFE": "Yamanın hedef yolu izin verilen alanın dışında",
    "PREPROCESSOR_PATCH_TARGET_MISSING": "Yamanın hedef dosyası yok",
    "PREPROCESSOR_PATCH_TARGET_LIMIT": "Yama bloğunda hedef sayısı sınırı aşıldı",
    "PREPROCESSOR_BRIDGE_NESTED": "Köprü bloğu başka bir köprü bloğunun içinde",
    "PREPROCESSOR_BRIDGE_FIELD_WITHOUT_BEGIN": "Köprü alanı %%BRIDGE_BEGIN dışında",
    "PREPROCESSOR_BRIDGE_FIELD_EMPTY": "Köprü alanının değeri boş",
    "PREPROCESSOR_BRIDGE_PORT_INVALID": "Köprü bağlantı noktası geçersiz",
    "PREPROCESSOR_BRIDGE_INCOMPLETE": "Köprü bloğunda HOST, PORT, TRANSPORT ya da PROTOCOL eksik",
    "PREPROCESSOR_BRIDGE_END_WITHOUT_BEGIN": "%%BRIDGE_END için başlangıç yok",
    "PREPROCESSOR_BRIDGE_WITHOUT_END": "Köprü bloğu kapatılmadı",
    "WAT_IMPORT_BINDING_MISSING": "WebAssembly içe aktarma bağlaması eksik",
    "UXB_TUPLE_TYPE_MISSING": "Ayraçlı dizi (a, b) hedef türü bilinmeden kullanıldı",
}
KATMAN_SINIF = {
    "preprocessor": "Preprocessor", "lexer": "Lexer", "parser": "Parser", "semantic": "Semantic",
    "ast_interpreter": "Interpreter", "mir_interpreter": "Interpreter", "mir_build": "MIR", "x64_build": "X64",
    "cli": "CLI", "source_load": "Path", "runtime": "Runtime", "x64_ast_codegen": "X64", "mir_x64_codegen": "X64",
}
ONEK_SINIF = (("PREPROCESSOR_", "Preprocessor"), ("PREPROCESS_", "Preprocessor"), ("LEX_INCLUDE", "Include"),
              ("LEX", "Lexer"), ("PARSER_", "Parser"), ("CLI_", "CLI"), ("FFI_", "FFI"), ("RUNTIME_", "Runtime"),
              ("MIR_", "MIR"), ("X64_", "X64"))
KOD = re.compile(r"\b(?:E\.\d{4}|[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+)\b")


class OkumaHatasi(Exception):
    pass


# ---------------------------------------------------------------- katalog
def katalog_oku(yol: Path = KATALOG) -> dict:
    kayit = {}
    if not yol.is_file():
        return kayit
    for satir in yol.read_text(encoding="utf-8-sig").splitlines():
        alan = [x.strip() for x in satir.split(";")]
        if len(alan) == 4 and not satir.startswith("#") and alan[0] != "kod":
            kayit[alan[0]] = {"sinif": alan[1], "en": alan[2], "tr": alan[3]}
    return kayit


def kod_sinifi(kod: str, kat: dict, katman: str = "") -> str:
    if kod in kat:
        return kat[kod]["sinif"]
    m = re.fullmatch(r"UXB_(\w+)_FAILED", kod)
    if m and m[1].lower() in KATMAN_SINIF:
        return KATMAN_SINIF[m[1].lower()]
    for onek, sinif in ONEK_SINIF:
        if kod.startswith(onek):
            return sinif
    return KATMAN_SINIF.get(katman.lower(), "General")


def kod_acikla(kod: str, kat: dict) -> str:
    if kod in kat:
        return kat[kod]["tr"]
    if kod in KATALOG_DISI:
        return KATALOG_DISI[kod]
    m = re.fullmatch(r"UXB_(\w+)_FAILED", kod)
    if m:
        return f"{m[1]} aşaması başarısız (genel aşama kodu)"
    return "katalogda ayrı açıklaması yok; iletiyi esas alın"


# ---------------------------------------------------------------- dosya okuma
def metin_oku(yol: Path) -> str:
    try:
        return yol.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return ""


def json_oku(yol: Path):
    """Zarflı, düz nesne ve düz dizi biçimlerini aynı içeriğe indirger; dosya yoksa None."""
    if not yol.is_file():
        return None
    try:
        veri = json.loads(metin_oku(yol))
    except json.JSONDecodeError as hata:
        raise OkumaHatasi(f"JSON çözümlenemedi: {yol} ({hata})") from hata
    return veri["payload"] if isinstance(veri, dict) and "payload" in veri else veri


def yol_duzelt(yol: str) -> str:
    return re.sub(r"\\{2,}", r"\\", yol or "")


def yuva_bul(verilen: Path) -> Path:
    yol = verilen.resolve()
    if yol.is_file():
        yol = yol.parent
    for aday in (yol, *yol.parents):
        if (aday / "json" / "run_manifest.json").is_file():
            return aday
    adaylar = [p.parent.parent for p in yol.glob("*/json/run_manifest.json")]
    if not adaylar:
        raise OkumaHatasi(f"derleme çıktısı bulunamadı: {verilen} (json/run_manifest.json yok)")
    return max(adaylar, key=lambda y: (y / "json" / "run_manifest.json").stat().st_mtime)


# ---------------------------------------------------------------- konum
def konum_bul(tani: dict) -> tuple:
    """(dosya, satır, sütun, dayanak) döndürür; bilinmeyen değer 0'dır."""
    kaynak = tani.get("source") if isinstance(tani.get("source"), dict) else {}
    dosya = yol_duzelt(kaynak.get("file", ""))
    if kaynak.get("known") and kaynak.get("line", 0) > 0:
        return dosya, kaynak["line"], kaynak.get("col", 0), "tanı kaydı"
    ileti = " ".join(tani.get(a) or "" for a in ("message", "message_tr", "message_en"))
    m = re.search(r"\[line (\d+):(\d+)\]", ileti) or re.search(r"\[(\d+):(\d+)\]", ileti) or re.search(r"@(\d+):(\d+)", ileti)
    if m and int(m[1]) > 0:
        return dosya, int(m[1]), int(m[2]), "ileti"
    m = re.search(r"\[?((?:[A-Za-z]:)?[^\[\]:\"]+\." + KAYNAK_UZANTI + r"):(\d+)", ileti)
    if m:
        return yol_duzelt(m[1].strip()), int(m[2]), 0, "ileti"
    return dosya, 0, 0, ""


def kaynak_goster(dosya: str, satir: int, sutun: int, cevre: int = 1) -> list:
    satirlar = metin_oku(Path(dosya)).splitlines() if dosya else []
    if not (0 < satir <= len(satirlar)):
        return []
    cikti = []
    for n in range(max(1, satir - cevre), min(len(satirlar), satir + cevre) + 1):
        metin = satirlar[n - 1].replace("\t", " ")
        cikti.append(f"  {'>' if n == satir else ' '} {n:>5} | {metin}")
        if n == satir and sutun > 0:
            cikti.append("          | " + " " * (sutun - 1) + "^")
    return cikti


def olasi_satirlar(dosya: str, ileti: str, en_cok: int = 5) -> list:
    """Konum yoksa iletide geçen adın kaynaktaki satırlarını bulur."""
    adlar = re.findall(r"\bCONST (\w+)", ileti) or re.findall(r"['\"]([A-Za-z_]\w*)['\"]", ileti)
    if not adlar or not dosya:
        return []
    kalip = re.compile(r"\b" + re.escape(adlar[0]) + r"\b", re.I)
    return [(n, s.strip()) for n, s in enumerate(metin_oku(Path(dosya)).splitlines(), 1) if kalip.search(s)][:en_cok]


# ---------------------------------------------------------------- yuva çözümleme
def yuva_coz(yuva: Path, kat: dict) -> dict:
    kunye = json_oku(yuva / "json/run_manifest.json") or {}
    sonuc = {"yuva": str(yuva), "kosu": kunye.get("run_id", ""), "durum": str(kunye.get("status", "")).upper(),
             "kaynak": yol_duzelt(kunye.get("source", "")), "surum": kunye.get("tool_version", ""),
             "hatalar": [], "uyarilar": [], "notlar": []}
    tani_belgesi = json_oku(yuva / "json/diagnostics/all_diagnostics.json") or {}
    if tani_belgesi.get("session_id") and sonuc["kosu"] and tani_belgesi["session_id"] != sonuc["kosu"]:
        sonuc["notlar"].append("Tanı belgesi başka bir koşuya ait; hatalar bu belgeden okunmadı.")
        tani_belgesi = {}
    for tani in tani_belgesi.get("diagnostics", []):
        if tani.get("severity") == "info":
            continue
        ileti = tani.get("message_tr") or tani.get("message", "")
        # Ayrıntı (ör. adın kendisi) bazen yalnız aşama günlüğündeki ham iletide bulunur.
        ingilizce = gunluk_ayrintisi(yuva, tani.get("code", "")) or tani.get("message_en", "")
        dosya, satir, sutun, dayanak = konum_bul(tani)
        ana = tani.get("code", "")
        # İletinin içindeki kod çoğu kez ana koddan daha özeldir.
        ic = [k for k in KOD.findall(ileti) if k != ana and (k in kat or f"[{k}]" in ileti or f"{k}:" in ileti)]
        ozel = ic[0] if ic else ana
        sinif = kod_sinifi(ozel, kat, tani.get("layer", ""))
        if sinif == "General":
            sinif = kod_sinifi(ana, kat, tani.get("layer", ""))
        asama, oneri, bak = SINIF[sinif]
        dosya = dosya or sonuc["kaynak"]
        kayit = {"kod": ana, "ozel_kod": ozel, "aciklama": kod_acikla(ozel, kat), "asama": asama, "ileti": ileti,
                 "ayrinti": "" if ingilizce in ("", ileti) or ingilizce in ileti else ingilizce, "dosya": dosya, "satir": satir, "sutun": sutun, "konum_dayanagi": dayanak, "oneri": oneri, "bak": bak,
                 "olasi_satirlar": [] if satir else olasi_satirlar(dosya, f"{ingilizce} {ileti}")}
        sonuc["uyarilar" if tani.get("severity") == "warning" else "hatalar"].append(kayit)
    if tani_belgesi.get("error_limit_reached"):
        sonuc["notlar"].append(f"Hata sınırına ({tani_belgesi.get('error_limit')}) ulaşıldı; listede olmayan hatalar bulunabilir.")
    if sonuc["durum"] == "RUNNING":
        sonuc["notlar"].append(yarim_kosu(yuva))
    if sonuc["durum"] == "FAIL" and not sonuc["hatalar"]:
        sonuc["hatalar"].append(kunyeden_hata(kunye, sonuc["kaynak"], kat))
    if sonuc["durum"] == "PASS":
        uretim_denetle(yuva, kunye, sonuc)
    return sonuc


def gunluk_ayrintisi(yuva: Path, kod: str) -> str:
    """layer_events.log birikir; yalnız son koşunun DIAG satırlarında kodu arar."""
    son_kosu = metin_oku(yuva / "logs/layer_events.log").rpartition("BEGIN|SOURCE_LOAD|")[2]
    for satir in son_kosu.splitlines():
        alan = satir.split("|", 3)
        if alan[0] == "DIAG" and len(alan) == 4 and kod and kod in alan[3]:
            return alan[3]
    return ""


def kunyeden_hata(kunye: dict, kaynak: str, kat: dict) -> dict:
    ileti = kunye.get("message", "") or "künyede ayrıntı yok"
    kodlar = KOD.findall(ileti)
    kod = kodlar[0] if kodlar else ""
    asama, oneri, bak = SINIF[kod_sinifi(kod, kat, kunye.get("phase", ""))]
    dosya, satir, sutun, dayanak = konum_bul({"message": ileti, "source": {"file": kaynak}})
    return {"kod": kod, "ozel_kod": kod, "aciklama": kod_acikla(kod, kat) if kod else "", "asama": asama, "ileti": ileti,
            "ayrinti": "", "dosya": dosya, "satir": satir, "sutun": sutun, "konum_dayanagi": dayanak, "oneri": oneri, "bak": bak,
            "olasi_satirlar": []}


def yarim_kosu(yuva: Path) -> str:
    acik = []
    for satir in metin_oku(yuva / "logs/layer_events.log").splitlines():
        alan = satir.split("|")
        if alan[0] == "BEGIN" and len(alan) > 1:
            acik.append(alan[1])
        elif alan[0] == "END" and len(alan) > 1 and alan[1] in acik:
            acik.remove(alan[1])
    if acik:
        return f"Koşu bitiş kaydı yazmamış; açık kalan aşama: {acik[-1]}. Derleyici sürüyor ya da beklenmedik biçimde kapanmış."
    return "Koşu bitiş kaydı yazmamış; açık kalan aşama saptanamadı."


def uretim_denetle(yuva: Path, kunye: dict, sonuc: dict) -> None:
    """Künye başarılıyken üretilmiş olması gereken dosyaların gerçekten bulunduğunu denetler."""
    if (kunye.get("execution") or {}).get("x64_build"):
        belge = yuva / "json/backend/x64/exe_artifact_manifest.json"
        exe = yol_duzelt((json_oku(belge) or {}).get("exe_path", ""))
        if exe and Path(exe).is_file():
            sonuc["notlar"].append(f"Üretilen program: {Path(exe)}")
        elif exe:
            sonuc["notlar"].append(f"Program yolu yazılmış ama dosya yok: {exe}")
    for ad in ("ast_exec_result.json", "mir_exec_result.json"):
        belge = yuva / "json/execution" / ad
        # Eski bir koşudan kalan sonuç dosyası yanıltmasın: künyeden belirgin biçimde eskiyse okunmaz.
        if belge.is_file() and belge.stat().st_mtime >= (yuva / "json/run_manifest.json").stat().st_mtime - 120:
            icerik = json_oku(belge) or {}
            if icerik.get("status") == "FAIL":
                sonuc["notlar"].append(f"Yorumlayıcı hatası ({ad}): {icerik.get('error_text', '')}")


def yuva_yaz(s: dict) -> None:
    print("=" * 72)
    print(f"Koşu     : {s['kosu']}\nSonuç    : {s['durum']}\nKaynak   : {s['kaynak']}\nKlasör   : {s['yuva']}")
    print("=" * 72)
    for baslik, liste in (("HATA", s["hatalar"]), ("UYARI", s["uyarilar"])):
        for no, h in enumerate(liste, 1):
            print(f"\n{baslik} {no}: {h['ozel_kod']}")
            print(f"  Açıklama : {h['aciklama']}")
            if h["ozel_kod"] != h["kod"]:
                print(f"  Genel kod: {h['kod']}")
            print(f"  Aşama    : {h['asama']}")
            print(f"  İleti    : {h['ileti']}")
            if h["ayrinti"]:
                print(f"  Ayrıntı  : {h['ayrinti']}")
            if h["satir"]:
                yer = f"{h['satir']}. satır" + (f", {h['sutun']}. sütun" if h["sutun"] else "")
                print(f"  Konum    : {h['dosya']}, {yer} (dayanak: {h['konum_dayanagi']})")
                for satir in kaynak_goster(h["dosya"], h["satir"], h["sutun"]):
                    print("  " + satir)
            else:
                print("  Konum    : kaydedilmemiş")
                for n, metin in h["olasi_satirlar"]:
                    print(f"     olası satır {n:>5} | {metin}")
            print(f"  Öneri    : {h['oneri']}")
            print(f"  Bakılacak: {h['bak']}")
    for n in s["notlar"]:
        print(f"\nNOT: {n}")
    if not s["hatalar"]:
        print("\nDerleme hatası kaydedilmemiş." if s["durum"] == "PASS" else "\nTanı kaydı bulunamadı.")
    elif len(s["hatalar"]) > 1:
        print("\nDüzeltmeye 1. hatadan başlayın; sonrakiler onun sonucu olabilir.")


# ---------------------------------------------------------------- derle
def derleyici_bul(verilen: str) -> Path:
    for aday in (verilen, os.environ.get("UXB_EXE", ""), str(KOK / "bin" / "uxb.exe"), shutil.which("uxb") or ""):
        if aday and Path(aday).is_file():
            return Path(aday).resolve()
    raise OkumaHatasi("uxb.exe bulunamadı; --uxb ile yolunu verin")


def derle(a, kat: dict) -> int:
    uxb, program = derleyici_bul(a.uxb), Path(a.program)
    if not program.is_file():
        raise OkumaHatasi(f"program bulunamadı: {program}")
    cikti = Path(a.cikti).resolve() if a.cikti else Path(tempfile.mkdtemp(prefix="uxb_hata_oku_"))
    komut = [str(uxb), *a.fiil.split(), str(program.resolve()), "--out-root", str(cikti), *a.ek]
    try:
        try:
            p = subprocess.run(komut, capture_output=True, timeout=a.sure)
        except subprocess.TimeoutExpired:
            print(f"ZAMAN AŞIMI: komut {a.sure} saniyede bitmedi. Sonsuz döngü ya da girdi bekleme olabilir.")
            return 1
        ozet = {"komut": komut, "cikis": p.returncode, "anlam": CIKIS.get(p.returncode, "tanımsız çıkış kodu")}
        ciktisi = p.stdout.decode("utf-8", "replace").strip()
        hata_kanali = p.stderr.decode("utf-8", "replace").strip()
        try:
            sonuc = yuva_coz(yuva_bul(cikti), kat)
        except OkumaHatasi:
            sonuc = None  # Komut satırı hatasında çıktı klasörü hiç açılmaz.
        if a.json:
            print(json.dumps({**ozet, "stdout": ciktisi, "stderr": hata_kanali, "sonuc": sonuc}, ensure_ascii=False, indent=2))
        else:
            print(f"Çıkış kodu: {p.returncode} ({ozet['anlam']})")
            if ciktisi:
                print("--- standart çıktı ---\n" + ciktisi)
            if sonuc:
                yuva_yaz(sonuc)
            elif hata_kanali:
                print("--- derleyici iletisi ---\n" + hata_kanali)
        return 0 if p.returncode == 0 else 1
    finally:
        if not a.cikti:
            shutil.rmtree(cikti, ignore_errors=True)  # Yalnız bu çağrının açtığı geçici klasör.


# ---------------------------------------------------------------- kod, ara, liste
def kod_yaz(kod: str, kat: dict) -> int:
    kod = kod.strip().upper()
    if re.fullmatch(r"\d{1,2}", kod):
        n = int(kod)
        print(f"Derleyici çıkış kodu {n}: {CIKIS.get(n, 'tanımsız')}")
        return 0 if n in CIKIS else 2
    asama, oneri, bak = SINIF[kod_sinifi(kod, kat)]
    print(f"{kod}\n  Açıklama : {kod_acikla(kod, kat)}")
    if kod in kat:
        print(f"  İngilizce: {kat[kod]['en']}")
    print(f"  Aşama    : {asama}\n  Öneri    : {oneri}\n  Bakılacak: {bak}")
    return 0 if kod in kat or kod in KATALOG_DISI or re.fullmatch(r"UXB_\w+_FAILED", kod) else 2


def ara(metin: str, kat: dict) -> int:
    m = metin.casefold()
    bulunan = [(k, v) for k, v in kat.items() if m in k.casefold() or m in v["tr"].casefold() or m in v["en"].casefold()]
    for k, v in bulunan:
        print(f"{k}  [{v['sinif']}]  {v['tr']}")
    print(f"{len(bulunan)} kod bulundu")
    return 0 if bulunan else 2


def liste(markdown: bool, kat: dict) -> int:
    if not markdown:
        for k, v in kat.items():
            print(f"{k}\t{v['sinif']}\t{v['tr']}")
        return 0
    for sinif in dict.fromkeys(v["sinif"] for v in kat.values()):
        satirlar = [(k, v["tr"]) for k, v in kat.items() if v["sinif"] == sinif]
        print(f"\n**{sinif}** ({len(satirlar)})\n\n| Kod | Açıklama |\n|---|---|")
        for k, tr in satirlar:
            print(f"| `{k}` | {tr.replace('|', chr(92) + '|')} |")
    return 0


# ---------------------------------------------------------------- test kanıtları
def test_oku(yol: Path) -> tuple:
    """Klasördeki sonuçları {(paket, test, motor): kayıt} olarak ve beklenti özetlerini döndürür."""
    ozetler = [yol] if yol.is_file() else sorted(yol.rglob("summary.json"))
    kayitlar, beklenti = {}, {}
    for o in ozetler:
        veri = json_oku(o)
        if isinstance(veri, dict) and isinstance(veri.get("results"), list):
            paket = o.parent.name
            beklenti[paket] = veri.get("cases_sha256", "")
            for r in veri["results"]:
                if isinstance(r, dict) and "case" in r and "engine" in r:
                    kayitlar[(paket, r["case"], r["engine"])] = r
    if not kayitlar:
        raise OkumaHatasi(f"test sonucu bulunamadı: {yol} (summary.json yok ya da biçimi farklı)")
    return kayitlar, beklenti


def dusus_sinifi(r: dict) -> str:
    adimlar = r.get("steps") or [{}]
    son = adimlar[-1].get("exit")
    if son == -999:
        return "zaman aşımı"
    if son == -998:
        return "çalıştırılacak dosya üretilmedi"
    if any(not d.get("matched") for d in (r.get("file_checks") or {}).values()):
        return "beklenen dosya farklı ya da yok"
    if len(adimlar) == 1:
        return "derleme ya da yorumlama sonucu beklenenden farklı"
    return "program çalışırken hata verdi" if son else "çıktı beklenenden farklı"


def test_yaz(yol: Path) -> int:
    kayitlar, _ = test_oku(yol)
    dusen = {k: r for k, r in kayitlar.items() if not r.get("passed")}
    print(f"Toplam {len(kayitlar)}, geçen {len(kayitlar) - len(dusen)}, düşen {len(dusen)}")
    for (paket, test, motor), r in sorted(dusen.items()):
        gozlenen = " | ".join(str(r.get("actual", "")).split("\n"))[:200]
        print(f"\n{paket} / {test} / {motor}\n  Sınıf   : {dusus_sinifi(r)}\n  Gözlenen: {gozlenen}")
    return 1 if dusen else 0


def karsilastir(eski_yol: Path, yeni_yol: Path) -> int:
    (eski, eb), (yeni, yb) = test_oku(eski_yol), test_oku(yeni_yol)
    for paket in sorted(set(eb) & set(yb)):
        if eb[paket] != yb[paket]:
            print(f"UYARI: {paket} paketinde beklentiler değişmiş; fark yalnız derleyiciye bağlanamaz.")
    grup = {}
    for k in sorted(set(eski) | set(yeni)):
        e, y = eski.get(k), yeni.get(k)
        if e is None or y is None:
            ad = "Yeni kapsam" if e is None else "Kapsam kaybı"
        else:
            ad = {(False, True): "Düzelme", (True, False): "Gerileme", (True, True): "Süreklilik",
                  (False, False): "Süren hata"}[(bool(e.get("passed")), bool(y.get("passed")))]
        grup.setdefault(ad, []).append(k)
    for ad in ("Gerileme", "Düzelme", "Süren hata", "Süreklilik", "Yeni kapsam", "Kapsam kaybı"):
        print(f"{ad:<12}: {len(grup.get(ad, []))}")
    for ad in ("Gerileme", "Düzelme", "Süren hata"):
        for k in grup.get(ad, []):
            print(f"  {ad}: {' / '.join(k)}")
    return 1 if grup.get("Gerileme") else 0


# ---------------------------------------------------------------- giriş
def main(argv=None) -> int:
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            akis.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="uXBasic hatalarını okur ve Türkçe açıklar.")
    alt = ap.add_subparsers(dest="is_")
    p = alt.add_parser("yuva", help="bir derleme çıktısını açıklar")
    p.add_argument("klasor", nargs="?", default="build")
    p.add_argument("--json", action="store_true", help="sonucu JSON olarak yazar")
    p = alt.add_parser("derle", help="programı derler ya da çalıştırır, sonucu açıklar")
    p.add_argument("program")
    p.add_argument("--fiil", default="run", help='uxb fiili: run, bld, mir, jsw, wat (varsayılan: run)')
    p.add_argument("--uxb", default="", help="uxb.exe yolu")
    p.add_argument("--cikti", default="", help="çıktı kökü; verilmezse geçici klasör kullanılır ve silinir")
    p.add_argument("--sure", type=int, default=120, help="zaman sınırı (saniye)")
    p.add_argument("--json", action="store_true")
    p.add_argument("--ek", action="append", default=[], help="derleyiciye ek seçenek; yinelenebilir (--ek=--strict)")
    p = alt.add_parser("kod", help="hata kodunu ya da çıkış kodunu açıklar")
    p.add_argument("kod")
    p = alt.add_parser("ara", help="katalogda metin arar")
    p.add_argument("metin")
    p = alt.add_parser("liste", help="bütün kodları listeler")
    p.add_argument("--markdown", action="store_true")
    p = alt.add_parser("test", help="düşen testleri sınıflandırır")
    p.add_argument("klasor")
    p = alt.add_parser("karsilastir", help="iki test koşusunu karşılaştırır")
    p.add_argument("eski")
    p.add_argument("yeni")
    a = ap.parse_args(argv if argv is not None else (sys.argv[1:] or ["yuva"]))
    if not a.is_:
        ap.error("bir iş adı verin")
    kat = katalog_oku()
    try:
        if a.is_ == "yuva":
            s = yuva_coz(yuva_bul(Path(a.klasor)), kat)
            print(json.dumps(s, ensure_ascii=False, indent=2)) if a.json else yuva_yaz(s)
            return 1 if s["hatalar"] or s["durum"] in ("FAIL", "RUNNING") else 0
        if a.is_ == "derle":
            return derle(a, kat)
        if a.is_ == "test":
            return test_yaz(Path(a.klasor))
        if a.is_ == "karsilastir":
            return karsilastir(Path(a.eski), Path(a.yeni))
        if not kat:
            raise OkumaHatasi(f"hata kataloğu bulunamadı: {KATALOG}")
        return kod_yaz(a.kod, kat) if a.is_ == "kod" else ara(a.metin, kat) if a.is_ == "ara" else liste(a.markdown, kat)
    except OkumaHatasi as hata:
        print(f"HATA: {hata}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
```
