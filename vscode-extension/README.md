# uXBasic Workbench 0.3.1

Bu eklenti uXBasic kaynak ağacını doğrudan okuyarak dil yüzeyini, tanıları, interpreter sonuçlarını ve bütün ana hedef derleme komutlarını VS Code içinde birleştirir. Ayrı ve çakışan eski yerel uXBasic eklentilerinin yerine kullanılır.

## Kaynakla eşzamanlı dil desteği

`tools/sync_language_surface.py` şu gerçek kaynak kayıtlarını tarar:

- `src/parser/lexer/lexer_keyword_table.fbs`
- `src/parser/parser/parser_stmt_registry.fbs`
- `src/parser/parser/parser_adim08_operator_contract.fbs`
- `src/parser/parser/parser_shared.fbs`
- `src/runtime/memory_exec.fbs`
- `src/preprocessor/preprocess_parser.fbs`
- `src/cli/cli_registry_adim41.fbs`

Son incelenen kaynakta üretilen yüzey:

```text
241 lexer keyword
88 parser statement
106 runtime built-in fonksiyon
40 built-in veri tipi
82 operatör
125 preprocessor yönergesi
176 CLI seçeneği
```

`uXBasic: Synchronize Lexer/Parser Language Surface` komutu grammar ve `generated/language-surface.json` dosyasını yeniden üretir. Built-in fonksiyonlar FFI, layout, conversion, math, string, time, file, keyboard, memory, pointer, collection ve big-number gruplarında ayrı renklendirilir.

## Dil özellikleri

- Kaynak tabanlı TextMate ve semantik renklendirme
- Komut, fonksiyon grubu, preprocessor, tip, veri yapısı, operatör, sabit ve ABI belirteçleri için ayrı kategoriler
- Completion, hover, signature help, document/workspace symbol ve definition provider
- `INCLUDE` ve `IMPORT` hedeflerini tıklanabilir document link olarak açma
- `libsx`, `include/modules`, `runtime`, `runtime_ext` ve kaynak wrapper'ları için çok satırlı kütüphane indeksi
- FUNCTION, SUB, EVENT, PIPE, THREAD, PARALEL, METHOD, PROPERTY, TYPE, STRUCT, UNION, CLASS, INTERFACE, ENUM, NAMESPACE ve MODULE için outline/folding
- İstek üzerine lexer/parser/semantic denetimi; büyük projelerde yavaşlamayı önlemek için otomatik kaydetme tanıları varsayılan olarak kapalıdır
- Compiler'ın lexer, parser, semantic, birleşik ve VS Code tanı JSON'larını Problems paneline aktarma
- Birden fazla dosyadan gelen tanıları doğru URI, satır ve sütuna yerleştirme

## Çalıştırma ve hedefler

### Native ve compiler katmanları

- AST interpreter
- MIR interpreter
- AST ↔ MIR çıktı karşılaştırması
- Tokens, AST, Semantic, HIR, MIR Full, MIR Verify ve artifact JSON
- x64 EXE üretimi
- C, C++ veya FreeBASIC kaynağından DLL üretimi
- uXBasic compiler ve core library build

### JavaScript ve QuickJS

- `--emit-js`, `--js-out`, `--js-runtime-out` ile compiler JS üretimi
- `runtime_ext/uxjsruntime/build_uxjsrt.bat` ile `uxjsrt.dll` üretimi
- `uxjsrt.dll` üzerinden runtime/context oluşturma, limit ayarlama, common runtime ve QuickJS provider bootstrap
- Üretilen programı değerlendirme ve `globalThis.uxbMain` girişini JSON argümanlarıyla çalıştırma
- Promise/job kuyruğunu tamamlayarak JSON sonuç alma

### WAT, WASM ve browser

- WAT üretimi
- WABT `wat2wasm.exe` ile WASM üretimi
- `wasm-validate.exe` ile doğrulama
- `uxwasmrt.dll`/Wasmtime üzerinden modül açma, export kontrolü ve sıfır ile dört i32 argümanlı çağrı
- JS + runtime JS + WAT + WASM + HTML + manifest + backend report içeren browser bundle
- Bundle'ı dosya olarak veya Python yerel HTTP sunucusunda açma

## Ana komutlar

- `uXBasic: Check Lexer / Parser / Semantic`
- `uXBasic: Synchronize Lexer/Parser Language Surface`
- `uXBasic: Open Generated Language Surface`
- `uXBasic: Re-index Libraries`
- `uXBasic: Run AST Interpreter`
- `uXBasic: Run MIR Interpreter`
- `uXBasic: Compare AST and MIR`
- `uXBasic: Export All Compiler Layers`
- `uXBasic: Emit JavaScript`
- `uXBasic: Run JavaScript with QuickJS`
- `uXBasic: Build QuickJS Runtime DLL`
- `uXBasic: Emit WebAssembly Text (WAT)`
- `uXBasic: Emit WebAssembly Binary (WASM)`
- `uXBasic: Validate WASM`
- `uXBasic: Run WASM Export`
- `uXBasic: Build WASM Runtime DLL`
- `uXBasic: Build Browser JS/WASM Bundle`
- `uXBasic: Open Browser Bundle`
- `uXBasic: Build x64 EXE`
- `uXBasic: Build Current C/C++/FreeBASIC DLL`
- `uXBasic: Build uXBasic Compiler`
- `uXBasic: Build Core Libraries`
- `uXBasic: Toolchain Profiles`
- `uXBasic: Toolchain Doctor`

## Workbench'i açma ve bir `.uxb` dosyasını çalıştırma

1. VS Code'da uXBasic kök klasörünü (`src`, `compiler` ve `bin` klasörlerini içeren `uxb`) açın. Eklenti bu kökü çalışma alanından bulur; bulunamazsa `uxbasic.workspaceRoot` ayarına kök klasörün yolunu yazın.
2. `Ctrl+Shift+P` ile `uXBasic: Open Workbench` komutunu çalıştırın veya sol etkinlik çubuğundaki **uXBasic** simgesini açın. Workbench'teki ağaçtan araçları, yorumlayıcıları, derleme hedeflerini ve üretilen çıktıları seçebilirsiniz.
3. Bir `.uxb` dosyasını editörde ya da Dosya Gezgini'nde sağ tıklayıp **uXBasic: Dosyayı Terminalde Çalıştır (AST)** komutunu seçin. Eklenti etkin profildeki `uxb` yolunu kullanır; varsayılan yol açık olan kaynak kökündeki `bin/uxb.exe` dosyasıdır. Komut dosyayı AST yorumlayıcısıyla çalıştırır ve gerçek program çıktısını VS Code terminalinde gösterir.
4. Her çalıştırmada `build/vscode/<dosya-adı>/` altında `ast.terminal.txt`, derleyicinin `ast.run.json` raporu ve terminal çıktısını/çalışma raporunu bir arada taşıyan `ast.result.json` oluşturulur. `uXBasic: Open Workbench` ile sonuçları görüntüleyebilir; derleyici yolunu veya diğer araçları **uXBasic: Toolchain Profiles** komutundan değiştirebilirsiniz.
5. Profildeki derleyici yolunu doğrulamak için **uXBasic: Toolchain Doctor** komutunu çalıştırın. Bu komut seçili profildeki `uxb` yolunu ve araçların kullanılabilirliğini raporlar.

## Profil sistemi

Profiller `.vscode/uxbasic.profiles.json` içinde saklanır. Her profil uXBasic, GCC, G++, NASM, FreeBASIC, Python, Node.js, WABT, QuickJS runtime, WASM runtime ve MSVC yollarını; ayrıca bütün çalıştırma/build komut şablonlarını taşır.

Önemli değişkenler:

```text
${uxbRoot} ${extensionRoot} ${workspaceFolder}
${file} ${fileDirname} ${fileBasenameNoExtension}
${outputDir} ${targetRoot} ${diagnosticsRoot}
${uxb} ${gcc} ${gxx} ${nasm} ${fbc} ${python} ${node}
${wat2wasm} ${wasmValidate} ${uxjsrtDll} ${uxwasmrtDll}
${astStdout} ${mirStdout} ${tokens} ${astJson} ${semanticJson}
${hirJson} ${mirJson} ${mirVerifyJson} ${artifactJson}
${js} ${jsRuntime} ${wat} ${wasm} ${browserHtml}
${exe} ${dll} ${dllImport}
```

MSVC C DLL örneği:

```bat
call "${msvcVsDevCmd}" && "${msvcCl}" /nologo /LD /O2 /Fe:"${dll}" "${file}"
```

## Kurulum

uXBasic kökünde:

```powershell
.\install_vscode_extension_local.bat
```

Eski yerel eklentileri temizleyerek kurmak için:

```powershell
pwsh .\UXB_VSCODE_WORKBENCH_WEB_20260729_PATCH\APPLY_PATCH.ps1 `
  -Root . `
  -InstallExtension `
  -RemoveOldExtensions
```

Çekirdek diagnostic düzeltmesi için:

```powershell
.\build_64.bat
```

Ardından VS Code'da `Developer: Reload Window` çalıştırın.

## Kısayollar

```text
Ctrl+Alt+C  lexer/parser/semantic kontrolü
Ctrl+Alt+A  AST interpreter
Ctrl+Alt+M  MIR interpreter
Ctrl+Alt+B  x64 EXE build
Ctrl+Alt+W  Workbench
```

`Ctrl+Alt+C` etkin dosyada derleyicinin tam lexer/parser/semantic kontrolünü
çalıştırır. Bu tarama büyük kaynaklarda zaman alabileceğinden kaydetme sırasında
otomatik çalıştırma varsayılan olarak kapalıdır; istenirse
`uxbasic.diagnosticsOnSave` ayarından açılabilir. Library completion sembolleri
önceden oluşturulmuş indeksten okunur; ilk completion isteğinde tüm kütüphane
ağacını eşzamanlı taramaz. Yeni sembol taraması için `uXBasic: Re-index Libraries`
komutunu açıkça çalıştırın.

## Üretilen dosyalar

```text
build/vscode/<kaynak>/
  diagnostics/
  ast.stdout.txt
  mir.stdout.txt
  ast.terminal.txt
  ast.run.json
  ast.result.json
  tokens.json
  ast.json
  semantic.json
  hir.json
  mir.full.json
  mir.verify.json
  targets/
    <kaynak>.js
    <kaynak>.wat
    <kaynak>.wasm
    quickjs.stdout.txt
    wasm.run.stdout.txt
    browser/index.html
    browser/program.js
    browser/program.wasm
    browser/manifest.json
  session.json
```

## Doğrulama

```powershell
Set-Location .\vscode-extension
npm test
```

Beklenen sonuç `SUMMARY pass=5 fail=0` olur.
