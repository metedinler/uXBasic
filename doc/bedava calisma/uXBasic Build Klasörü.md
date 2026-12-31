Bilmeyen kullanıcılar için hazırlayacağınız **"uXBasic Build Klasörü"** rehberine doğrudan kopyalayıp koyabileceğiniz, **özel derleme/dosya adlarından arındırılmış ve tamamen genel (pseudo) yapıda** bir doküman şablonu hazırladım.

---

# uXBasic Build Klasörü Yapısı ve Kullanım Rehberi

Bir uXBasic derleyici sürümünü (build) derleyip test ettiğinizde oluşan çıktı klasörü, **derleme günlüklerini**, **hangi derleyiciyle test yapıldığına dair kimlik bilgisini** ve **çoklu motor test sonuçlarını** hiyerarşik olarak saklar.

### 1. Genel Klasör Hiyerarşisi (Pseudo Yapı)

```text
<build_kimligi>/
├── derleme.log                     # Derleyicinin kendi derlenme günlüğü
└── <asama_veya_paket_grubu>/       # Örn: yeni/, eski/ veya karsilastirma/
    └── <test_paketi_adi>/          # Örn: tests_<ozellik>_<tarih>/
        ├── run_identity.json       # Bu test koşusunun kimlik ve sürüm bilgisi
        ├── summary.json            # Tüm paketin toplu özet raporu (PASS/FAIL)
        └── <test_adi>/             # Tekil bir test senaryosu
            ├── AST/
            │   └── result.json     # AST yorumlayıcı sonucu
            ├── AST-x64/
            │   └── result.json     # AST üzerinden x64 derleme sonucu
            ├── MIR/
            │   └── result.json     # MIR ara kod motoru sonucu
            ├── x64/
            │   └── result.json     # Doğrudan x64 makine kodu sonucu
            ├── JS/
            │   └── result.json     # JavaScript transpiler/çalıştırma sonucu
            └── WASM/
                └── result.json     # WebAssembly motoru sonucu
```[cite: 1]

---

### 2. Klasör ve Alt Klasörlerin Görevleri

| Katman / Ad | Tür | Açıklama |
| :--- | :--- | :--- |
| **`<build_kimligi>/`** | Ana Klasör | Tek bir derleyici derlemesine (build) ait tüm kanıtların kök dizinidir. |
| **`derleme.log`** | Dosya | Derleyicinin kaynak koddan üretilmesi sırasındaki tüm derleyici çıktısı, uyarılar ve hatalar burada tutulur. |
| **`<asama_veya_paket_grubu>/`** | Alt Klasör | Genellikle `yeni/` (güncel build) gibi test gruplarını ayıran üst katmandır. |
| **`<test_paketi_adi>/`** | Alt Klasör | Belirli bir dil özelliğini veya regresyon grubunu (tip dönüşümü, parser, NaN/Inf vb.) kapsayan test paketidir. |
| **`run_identity.json`** | Dosya | Testin hangi derleyici binary'siyle, hangi tarihte ve hangi ayarlarla koşulduğunu belgeleyen kimlik dosyasıdır. |
| **`summary.json`** | Dosya | Paket içindeki tüm alt testlerin ve motorların toplu başarı/başarısızlık özetini tutar. Tek tek klasör gezmeden genel durumu görmek için kullanılır. |
| **`<test_adi>/`** | Alt Klasör | Paket içindeki tek bir senaryoya (ör. açık tip dönüşümü, tekli eksi operatörü, hata yakalama vb.) ait sonuç klasörüdür. |
| **`AST/`, `AST-x64/`, `MIR/`, `x64/`, `JS/`, `WASM/`** | Alt Klasörler | Aynı testin farklı uXBasic çalışma/hedef motorlarındaki çıktılarını ayrı ayrı saklar. *(Not: Bazı eski veya özel koşularda `AST_X64`, `X64` gibi farklı yazımlar görülebilir.)* |
| **`result.json`** | Dosya | İlgili testin o motordaki ayrıntılı sonucunu (beklenen/alınan çıktı, çıkış kodu, geçti/kaldı durumu) içerir. |[cite: 1]

---

### 3. Build Klasörünü İnceleme Sırası (Adım Adım)

Yeni bir build klasörü açıldığında tüm alt klasörlere tek tek bakmak yerine şu sırayı izlemek yeterlidir:

1. **Derleme Sağlığı (`derleme.log`):** İlk olarak `<build_kimligi>/derleme.log` dosyasının son satırları kontrol edilir; derlemede `error` veya `fatal` olmamalıdır.
2. **Toplu Durum (`summary.json`):** Her `<test_paketi_adi>/` içindeki `summary.json` dosyası açılarak başarısız (`fail` / `error`) test sayısı kontrol edilir.
3. **Kimlik Doğrulama (`run_identity.json`):** Sonuçların doğru build sürümüne ait olduğundan emin olmak için `run_identity.json` kontrol edilir.
4. **Hata İncelemesi (`result.json`):** Sadece `summary.json`'da başarısız görünen testlerin ilgili motor klasöründeki `result.json` dosyası incelenir.

---

### 4. Pseudo Kod ile Hızlı Kontrol Mantığı

Bilmeyen kullanıcılar için bir build klasörünü denetleyen mantık şu şekildedir:

```text
FONKSIYON build_klasorunu_kontrol_et(build_dizini):
    # 1. Derleme günlüğünü kontrol et
    log = oku(build_dizini + "/derleme.log")
    EGER log icinde "error" veya "fatal" VARSA:
        yazdir("DERLEME HATASI VAR -> önce derleme.log incelenmeli")
        DUR

    # 2. Her test paketini tara
    HER paket ICIN bul(build_dizini, "<asama_veya_paket_grubu>/*"):
        kimlik = json_oku(paket + "/run_identity.json")
        ozet   = json_oku(paket + "/summary.json")

        yazdir("Paket:", paket, "| Build:", kimlik)

        # 3. Sadece başarısız sonuçları raporla
        HER test_sonucu ICIN bul(paket, "<test_adi>/<motor>/result.json"):
            veri = json_oku(test_sonucu)
            EGER veri.passed == FALSE veya veri.status IN ["fail", "error"]:
                yazdir("HATALI TEST:", test_sonucu)
                yazdir("  Beklenen:", veri.expected, "Alinan:", veri.actual)

```

---

İsterseniz **başka build klasörlerini** (ör. içinde `eski/`–`yeni/` karşılaştırması, performans logları veya ek rapor dosyaları olanları) da paylaşabilirsiniz; onların yapısını da inceleyip bu belgeye eklenebilecek ortak başlıkları çıkarırım.