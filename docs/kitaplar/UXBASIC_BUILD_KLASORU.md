# uXBasic Build Klasörü

**Yapısı, belgeleri, günlükleri ve hata çözümleme yöntemi**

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

**Ekler**

- [Ek A. Dosya dizini](#ek-a-dosya-dizini)
- [Ek B. Terimler sözlüğü](#ek-b-terimler-sözlüğü)

---

# Birinci Kısım — Genel Düzen

## 1. Giriş ve kapsam

uXBasic derleyicisi bir kaynak programı çalıştırırken ya da derlerken çok sayıda dosya üretir: ara gösterimler, assembly metni, nesne dosyası, yürütülebilir program, web paketi, tanı belgeleri ve günlükler. Bu dosyaların toplandığı yer, proje kökündeki `build` klasörüdür.

`build` bir **üretim alanıdır**. İçindekiler kaynak koddan ya da araçlardan türetilir; bu nedenle klasör sürüm denetiminin dışında tutulur (`.gitignore` içinde `/build/`). Dilin kaynak kodu `src`, testlerin kaynağı `tests`, belgeler `docs` altındadır.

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

### 1.2 Gösterim kuralları

| Gösterim | Anlamı |
|---|---|
| `<yuva>` | Bir derlemenin yazdığı klasör (`son`, `son_2` …) |
| `<koşu_kimliği>` | Derleyicinin her çalışmaya verdiği benzersiz ad |
| `<kaynak_adı>` | Kaynak dosyanın uzantısız adı |
| `<motor>` | Programı çalıştıran ya da derleyen yol (AST, MIR, x64, JS, WASM) |
| `<build_kimliği>` | Belirli bir derleyici sürümünün deneme adı |

Kod bloklarındaki yordamlar yalancı koddur; doğrudan çalıştırılmak için değil, izlenecek mantığı göstermek için yazılmıştır.

---

## 2. Üst düzey düzen

`build` altındaki öğeler dört sınıfa ayrılır.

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

| Dosya | Görevi |
|---|---|
| `compiler_hosts.json` | Üretilen derleyicilerin künyesi (`uxb.compiler_hosts.v1`) |
| `uxb_runtime.dll` | Derleyicinin kullandığı çalışma zamanı |
| `libuxb_runtime.dll.a` | Bağlayıcının DLL'i tanıması için gereken içe aktarma kitaplığı |

`compiler_hosts.json` içinde `x64`, `x64_alias`, `x86`, `target_codegen` ve `generated_at` alanları bulunur. Kaynaklar son derlemeden yeni değilse betik derleme yapmaz ve `COMPILER_UP_TO_DATE` iletisini verir.

Derleyici özel bir çıktı yoluna üretilirse yanına `compiler_interpreter_runtime.json` yazılır. Bu belge, yorumlayıcının gereksindiği dosyaları ad, boyut ve SHA-256 özetiyle listeler.

### 3.3 `runtime` — çalışma zamanı kitaplığı

Çalışma zamanı, derlenmiş programların çalışırken başvurduğu ortak hizmetleri (metin, dosya, görev, bellek ve benzeri) sağlayan DLL'dir. Her derleme kendi alt klasörüne yazılır:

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

`.wat` metni doğrudan çalışmaz; `wat2wasm` aracı onu `.wasm` ikilisine dönüştürür. Çalışma zamanı dosyaları programla birlikte taşınmalıdır.

---

# Üçüncü Kısım — Belge ve Günlük Biçimleri

## 9. JSON belgelerinin ortak biçimi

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

Dosya yalnız ayrıştırma hatasında yazılır. Sonraki başarılı koşu eski dosyayı kaldırmaz.

### 11.4 Çıktı kanalları

| Kanal | Taşıdığı içerik |
|---|---|
| Standart çıktı (stdout) | Program çıktısı ve bilgi iletileri |
| Standart hata (stderr) | Tanılar |
| Günlük dosyası | Kalıcı kayıt |

`--diag-format json` seçeneği, tanıları standart hata kanalına `uxb.diagnostics.v1` biçiminde yazar.

---

# Dördüncü Kısım — Hata Çözümleme

## 12. Hata kodları

### 12.1 Kaynak

Kodlar ve iki dilli iletileri `i18n/hata_katalogu.csv` dosyasında tutulur:

```text
kod;sinif;en;tr
```

### 12.2 Kod aileleri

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

Düzeltmeye **ilk hatadan** başlanır. Sonraki hatalar ilk hatanın sonucu olabilir.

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

Her testte bütün motorların bulunması gerekmez. Motor listesi testin tanımından ya da koşu seçeneğinden gelir; bir motor klasörünün eksikliği, bu tanıma bakılmadan başarısızlık sayılmaz.

### 16.2 Derleyici günlüğü — `derleme.log`

```text
FBC_BUILD_START arch=x64 generator=<üretici> source=<ana kaynak>
FBC_BUILD_END arch=x64 exit=<kod> elapsed_seconds=<süre>
OK: x64 compiler=<üretilen derleyici>
COMPILER_ARCH=x64
```

| İçerik | Yorumu |
|---|---|
| `exit=0` ve `OK:` satırı | Derleyici üretildi |
| `<dosya>(<satır>) error <n>: …` | Kaynakta hata var; derleyici üretilmedi |
| `<dosya>(<satır>) warning <n>…` | Uyarı; tek başına üretimi durdurmaz |

Günlükte yalnız “error” sözcüğünü aramak yanıltıcıdır; sözcük değişken adlarında ve uyarı metinlerinde de geçebilir.

### 16.3 Koşu kimliği — `run_identity.json`

```json
{
  "compiler_sha256": "<derleyici özeti>",
  "cases_sha256": "<beklentilerin özeti>",
  "native_runtime_sha256": "<çalışma zamanı özeti>"
}
```

SHA-256, dosya içeriğinden hesaplanan parmak izidir; içerik değişirse özet de değişir. `native_runtime_sha256` yalnız ayrı bir çalışma zamanı seçildiğinde yazılır. Yarıda kalan bir koşu, ancak bu değerler aynıysa sürdürülür.

### 16.4 Paket özeti — `summary.json`

| Alan | Anlamı |
|---|---|
| `compiler`, `sha256` | Kullanılan derleyici ve özeti |
| `cases_sha256` | Test beklentilerinin özeti |
| `total`, `passed`, `failed` | Toplam, geçen ve düşen kontrol sayısı |
| `results` | Bütün test sonuçları |

`total`, test sayısını değil **test × motor** sayısını gösterir. Dört motorda koşan on test, kırk kontrol eder.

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

---

## 18. Saklama, taşıma ve gizlilik

### 18.1 Saklama ölçütleri

| Öğe | Yeniden üretilebilir mi? | Yaklaşım |
|---|---|---|
| Çalışma yuvaları | Evet, kaynak ve derleyici varsa | Sonraki koşu yeniler |
| `compiler`, `runtime` | Evet, araç zinciri varsa | Kullanımda olduğundan korunur |
| `scratch` | Genellikle | Sahibi gerek kalmadığını doğrular |
| Test kanıtı | Aynı sonuç ancak aynı ikiliyle | Karar dayanağı olduğu sürece saklanır |
| Eski ikili arşivi | Her zaman değil | Karşılaştırma gereksinimine göre saklanır |

Bir alan kaldırılmadan önce, onu kullanan süreç, betik ve ortam değişkeni bulunmadığı doğrulanır. `UXB_NATIVE_RUNTIME_DIR` ile gösterilen bir `runtime` alt klasörünün kaldırılması, sonraki derlemeleri bozar.

### 18.2 Taşıma

- Yerel program DLL'leriyle, web programı çalışma zamanı dosyalarıyla taşınır.
- JSON ve günlüklerdeki yollar üretildikleri bilgisayara aittir; klasör taşındığında güncellenmez.
- Üretilen `.bat` dosyaları yerel araç yollarına bağlı olabilir; başka bilgisayarda derleme yinelenir.

### 18.3 Gizlilik

Belgelerde ve günlüklerde şu bilgiler bulunabilir:

| Bilgi | Bulunduğu yer |
|---|---|
| Kullanıcı ve klasör adları | Neredeyse bütün yollar |
| Komut satırları | `calisma_gunlugu.tsv`, `result.json` |
| Kaynak kodun kendisi | `original_source.uxb`, `preprocessed.uxb`, `tokens.json`, `ast.json` |
| Program çıktısı | `execution/*`, `result.json` |

Bir yuva ya da test kanıtı paylaşılmadan önce bu alanlar gözden geçirilir. Hata bildirimi için çoğunlukla şu dört dosya yeterlidir: `run_manifest.json`, `all_diagnostics.json`, `<kaynak_adı>.hata.log` ve `layer_events.log`.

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
| Yuva | Bir koşunun çıktılarını yazdığı klasör |
| Zarf | Belgeye özgü içeriği saran ortak başlık |
