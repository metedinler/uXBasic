# uXBasic test arayüzü ve komut satırı — kullanım (2026-12-17)

**Dosyaların yeri** (canlı ağaç):

    C:\Users\mete\Downloads\BasicOyunSource\UXBc_Clean\UXBc\uxb\tools\test_arayuzu\uxb_test_arayuzu.py
    C:\Users\mete\Downloads\BasicOyunSource\UXBc_Clean\UXBc\uxb\tools\test_arayuzu\KULLANIM.md

Aynı iki dosyanın kopyası çalışma ağacında da var:

    C:\Users\mete\OneDrive\Desktop\uxb\uxbasic-feature-test-analysis-517c77\tools\test_arayuzu\

Komutlar canlı ağacın kökünden çalışır, çünkü testler, derleyiciler ve çalışma zamanı orada:

```powershell
cd C:\Users\mete\Downloads\BasicOyunSource\UXBc_Clean\UXBc\uxb
```

VS Code'da bu klasörü açın (**File → Open Folder**), sonra **Terminal → New Terminal** ile komut yazın.

Gerekenler:
- **Python 3.** `python --version` komutu bir sürüm yazmalı.
- **Node.js.** Yalnız JS ve WASM motorları için gerekir.
- Ek Python paketi gerekmez; pencere tkinter ile açılır.

---

## 1. Pencereli test arayüzü

```powershell
python tools\test_arayuzu\uxb_test_arayuzu.py
```

**Üst çubuk**
- **Derleyici:** Varsayılan, `bin` altındaki en yeni `uxb_claude_*.exe` (bugün `uxb_claude_a15r.exe`).
- **Runtime:** Native çalışma zamanı klasörü, `build\runtime\claude_s788`.
- **■ Durdur:** Koşuyu keser.

**Sekme 1: Motor matrisi**
1. **Test klasörü** seçin. Varsayılan `tests\anahtar_kapsam`; `tests\kv_kapanis` da olur.
2. Motorları işaretleyin: AST, MIR, x64, AST-x64, JS, WASM. AST ve AST-x64 dondurulmuştur.
3. **▶ Matrisi koş** düğmesine basın.
4. Tabloda her satır bir program, her sütun bir motordur:
   - `✓ geçti`: çıktı beklenenle aynı.
   - `✗ KALDI`: çıktı farklı.
   - `—`: o motor için beklenti yok.
5. Satıra tıklayınca alt panelde programın kaynağı, beklenen çıktı ve her motorun gerçek çıktısı görünür.
6. **Yalnız kalanları göster** kutusu yalnız düşenleri listeler.
7. **Rapor kaydet** düğmesi HTML (tarayıcıda açılır), JSON ya da CSV (Excel) yazar.

**Sekme 2: Test paketleri**
- `tests\<paket>\run*.ps1` koşucularını listeler.
- `TUM_PAKETLER` bütün katalogu koşar. `TUM_PAKETLER_ZORLA` aynısını önbelleği yok sayarak yapar.
- Ctrl ya da Shift ile birden çok paket seçin, **▶ Seçilenleri koş** düğmesine basın.
- Günlükte PASS satırları yeşil, FAIL satırları kırmızı görünür. Tablo her paket için toplam, geçen, kalan ve süreyi gösterir.

**Sekme 3: Tek program**
- Bir `.uxb` dosyası seçin, motorları işaretleyin, **▶ Çalıştır** düğmesine basın.
- Dosyanın yanında `expected\` klasörü varsa sonuç GEÇTİ ya da KALDI olarak da yazılır.

---

## 2. Test aracının komut satırı

Ortak seçenekler alt komuttan **önce** yazılır:
- `--uxb <exe>`
- `--runtime <klasör>`

| Ne istiyorsunuz | Komut |
|---|---|
| Hangi derleyiciler var | `python tools\test_arayuzu\uxb_test_arayuzu.py derleyiciler` |
| Hangi test paketleri var | `python tools\test_arayuzu\uxb_test_arayuzu.py paketler` |
| Anahtar sözcük testleri, ürün motorları, HTML rapor | `python tools\test_arayuzu\uxb_test_arayuzu.py matris tests\anahtar_kapsam --motorlar MIR,x64,JS,WASM --paralel 6 --html reports\anahtar.html` |
| Altı motor, yalnız kalanları yaz | `python tools\test_arayuzu\uxb_test_arayuzu.py matris tests\anahtar_kapsam --motorlar AST,MIR,x64,AST-x64,JS,WASM --paralel 6 --sessiz` |
| Tek sözcüğün testleri | `python tools\test_arayuzu\uxb_test_arayuzu.py matris tests\anahtar_kapsam --filtre ak_restore` |
| kv kapanış paketi, JSON | `python tools\test_arayuzu\uxb_test_arayuzu.py matris tests\kv_kapanis --paralel 6 --json reports\kv.json` |
| Belirli derleyiciyle paket koş | `python tools\test_arayuzu\uxb_test_arayuzu.py --uxb bin\uxb_claude_a15r.exe paket kv_kapanis cli_redesign --paralel 6` |
| Bütün paketler | `python tools\test_arayuzu\uxb_test_arayuzu.py paket TUM_PAKETLER` |
| Tek program, seçilen motorlar | `python tools\test_arayuzu\uxb_test_arayuzu.py program tests\kv_kapanis\s805_catch_kisa.uxb --motorlar MIR,x64,JS,WASM` |
| Anahtar sözcük testlerini yeniden üret | `python tests\anahtar_kapsam\uret_anahtar_testleri.py` |

Çıkış kodları:
- `0`: hepsi geçti.
- `1`: en az bir KALDI.
- `2`: kullanım hatası.

---

## 3. uXBasic derleyicisinin kendi komutları (`uxb`)

Aşağıda `uxb` yerine kullandığınız exe'yi yazın, örneğin `bin\uxb_claude_a15r.exe`. Tam liste için `uxb hlp --all`, tek komutun yardımı için `uxb hlp run` yazın.

### 3.1 Programı çalıştırma (yorumlayıcı)

```powershell
bin\uxb_claude_a15r.exe run oyun.uxb
```

```powershell
bin\uxb_claude_a15r.exe run oyun.uxb -e mir
```

```powershell
bin\uxb_claude_a15r.exe run oyun.uxb -e both
```

- İlki AST yorumlayıcıda çalıştırır (dondurulmuş motor).
- `-e mir` MIR yorumlayıcıda çalıştırır; ürün yolu budur.
- `-e both` iki motorda çalıştırıp karşılaştırır.
- `--max-steps 100000` sonsuz döngüye karşı adım sınırı koyar.

### 3.2 Windows x64 EXE üretme

```powershell
bin\uxb_claude_a15r.exe bld oyun.uxb -o bin\oyun.exe --run
```

Zincir şöyle işler: MIR → `program.asm` → NASM → gcc bağlayıcı → `oyun.exe`. `--run` verilirse exe üretildikten sonra hemen çalıştırılır. Exe'nin yanında `uxb_runtime.dll` bulunmalı (S-475 açık). Assembly dosyasını görmek için:

```powershell
bin\uxb_claude_a15r.exe asm oyun.uxb -o oyun.asm
```

### 3.3 JavaScript ve WebAssembly

```powershell
bin\uxb_claude_a15r.exe js oyun.uxb -o web\oyun.js
```

```powershell
node web\oyun.js
```

```powershell
bin\uxb_claude_a15r.exe wat oyun.uxb --emit-wasm --wasm-out web\oyun.wasm --wat-out web\oyun.wat --wat2wasm=tools\wabt\bin\wat2wasm.exe
```

```powershell
node web\run_wasm.js
```

- `js` komutu JS dosyasını üretir, `node` onu çalıştırır.
- `wat` komutu `.wat` metnini ve `.wasm` dosyasını, yanına da `run_wasm.js` dosyasını yazar. `node web\run_wasm.js` programı çalıştırır.
- `web oyun.uxb` komutu tarayıcıda açılacak bir HTML sayfası üretir.

### 3.4 Derleme aşamalarını inceleme

| Komut | Ne gösterir |
|---|---|
| `uxb pp oyun.uxb -D HATA=1` | Önişlemci sonrası kaynak |
| `uxb lex oyun.uxb` | Belirteçler (token) |
| `uxb par oyun.uxb` / `uxb ast oyun.uxb` | Ayrıştırma ağacı |
| `uxb sem oyun.uxb` | Anlam denetimi |
| `uxb hir oyun.uxb` / `uxb mir oyun.uxb --dump mir` | Ara diller |
| `uxb run oyun.uxb --stop-after sem` | Yalnız denetim; çalıştırmaz |

### 3.5 Denetim ve araçlar

| Komut | Ne yapar |
|---|---|
| `uxb chk oyun.uxb` | Kaynak denetimi |
| `uxb gate` | Proje kapısı |
| `uxb ver` | Sürüm |
| `uxb info` | Kurulum bilgisi |
| `uxb ffi`, `uxb map`, `uxb mtx` | DLL arayüzü, kaynak haritası, yüzey matrisi |

Henüz uygulanmamış komutlar `fmt`, `doc` ve `rel`'dir. Çalıştırılırsa 30 çıkış koduyla "henüz uygulanmadı" derler. x86 hedefi emekli edilmiştir.

### 3.6 Sık seçenekler

| Seçenek | Anlamı |
|---|---|
| `-o` | Çıktı yolu |
| `-I` | Ek include klasörü |
| `-D AD=DEGER` | Önişlemci tanımı |
| `-q` | Sessiz |
| `-L en` | İletiler İngilizce |
| `--diag-format json` | Hatalar JSON biçiminde |
| `--runtime-dir <klasör>` | Native çalışma zamanı klasörü |
| `@komutlar.uxcli` | Argümanları dosyadan okur |

Çıkış kodları:
- `0`: başarı.
- `2`: geçersiz değer ya da yol.
- `20`: CLI hatası.
- `30`: henüz uygulanmadı.
- Diğer kodlar: hatanın çıktığı aşamanın kodu.

---

## 4. Sonuç nasıl okunur

Bilinçli olarak KALDI veren testler, karar verilmiş ama bitmemiş işleri gösterir:
- `ak_cplen_*`: S-807.
- `ak_protected_04/05`: S-232.
- `ak_operator_*`: S-381.
- `ak_f128_*` (MIR): S-415.
- `ak_deflng_01/02`: S-814.
- `ak_object_*`: S-815.

S-808 (BIGINT) ve S-809 (eski işleç adları) `uxb_claude_a15p` ve sonraki adaylarda uygulandı. Bu adaylarla `ak_bigint_*`, `ak_nxor_*`, `ak_eqv_*`, `ak_eqa_*` ve `ak_iff_04` testleri geçer.
