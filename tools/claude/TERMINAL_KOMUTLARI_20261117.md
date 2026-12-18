# Terminal komutları ve amaçları (Claude, 17 Kasım 2026)

## A. Windows (PowerShell 7, depo kökü `uxb\`)

| Amaç | Komut |
|---|---|
| Derleyici açılıyor mu (WinError 623 ayırma) | `.\build\compilers\codex_p11_20261116\uxb.exe help ; $LASTEXITCODE` |
| Aday kimliğini doğrula | `Get-FileHash .\build\compilers\codex_p11_20261116\uxb.exe -Algorithm SHA256` |
| Tek programı AST motorunda çalıştır | `.\build\compilers\codex_p11_20261116\uxb.exe run tests\p11_scalar_each_typed\akis.uxb --out-root build\p11\akis\AST` |
| Aynı programı canonical MIR'de çalıştır | `… run <dosya> --out-root <klasör> --interpreter-backend MIR` |
| JS üret ve çalıştır | `… jsw <dosya> --out-root <klasör> --js-out <klasör>\program.js ; node <klasör>\program.js` |
| MIR-x64 yerel derleme | `$env:UXB_NATIVE_RUNTIME_DIR="$PWD\build\runtime\codex15" ; … bld <dosya> --out-root <klasör> -o <klasör>\program.exe` |
| Eski AST-x64 (P12 ölçümü) | yukarıdaki komuta `--x64-mode AST` ekle |
| AST+MIR+x64(+AST-x64) yan yana | `.\tools\claude\uxb_run3.ps1 -File tests\p11_scalar_each_typed\f32_f64.uxb -Uxb .\build\compilers\codex_p11_20261116\uxb.exe -Legacy` |
| Çıktıyı beklenenle karşılaştır | `Compare-Object (Get-Content beklenen.txt) (Get-Content cikti.txt)` (çıktı yoksa eşit) |
| CL-04 düzeltmesini sına (yeni derlemeden sonra) | `… run tests\p11_scalar_each_typed\boolean.uxb --out-root ..\uxb_cl04_deneme` (çökmemeli) |
| `And` + dizi erişimi kalıbını tüm kaynakta ara (KN-D) | `Get-ChildItem src -Recurse -Filter *.fbs \| Select-String -Pattern '(>|>=)\s*0\s+And\s+\w+\(\w+(\s*-\s*1)?\)'` |
| Bir dosyayı son kim/ne zaman değiştirdi | `Get-Item src\codegen\x64\code_generator.fbs \| Select-Object LastWriteTime, Length` |
| Derleyiciyi yeniden derle | `.\build_64.ps1 -Force -OutputPath build\compilers\<ad>\uxb.exe` |

## B. Linux + Wine (Windows derleyicisini değiştirmeden çalıştırmak)

| Amaç | Komut |
|---|---|
| Wine kur | `sudo apt-get update && sudo apt-get install -y --no-install-recommends wine wine64` |
| Wine uyarılarını kapat, önek seç | `export WINEDEBUG=-all WINEPREFIX=$HOME/.wine` |
| Wine C: sürücüsünü oluştur | `wineboot -i` |
| Aday + testleri C:\uxb altına koy | `cp -r build/compilers/codex_p11_20261116 $WINEPREFIX/drive_c/uxb/build/compilers/ ; cp -r tests/p11_scalar_each_typed $WINEPREFIX/drive_c/uxb/tests/` |
| Tek program, AST | `wine 'C:\uxb\build\compilers\codex_p11_20261116\uxb.exe' run 'C:\uxb\tests\p11_scalar_each_typed\akis.uxb' --out-root 'C:\uxb\build\o'` |
| Paket × motor koşusu | `python3 tools/claude/uxb_wine_kos.py codex_p11_20261116 tests/p11_scalar_each_typed AST,MIR,JS` |
| İkili kimliği | `sha256sum uxb.exe` |

Notlar:
- Wine altında yollar `C:\…` biçiminde verilmeli; `Z:\` veya `..\` ile başlayan yol CL-04 çökmesini tetikler.
- Test dosyasına `nul`, `con`, `aux`, `prn` adı verilmez; Windows bunları aygıt sayar, çıktı boş gelir.
- Koşucu `INFO`/`WARN` satırlarını atar, kalan çıktıyı `expected/<ad>.txt` ile birebir karşılaştırır.

## C. Kök neden ayırma (17 Kasım akşam eki)

| Amaç | Komut |
|---|---|
| Ayrıştırıcının ürettiği AST'yi JSON'a dök (katlama öncesi ağaç) | `uxb.exe ast prog.uxb --ast-json-out build\prog.ast.json --out-root build\ak` |
| Hatayı yapılandırılmış JSON olarak al (kod/katman/kaynak konumu) | `uxb.exe sem prog.uxb --out-root build\s --diag-format=json --all-diagnostics-json-out build\prog.diag.json` |
| AST JSON'u ağaç olarak yazdır | `python -c "import json;d=json.load(open('build/prog.ast.json',encoding='utf-8-sig'));exec('def w(n,k=0):\n print(\"  \"*k+n[\"kind\"],n[\"value\"],n[\"op\"])\n [w(n[s],k+1) for s in (\"left\",\"right\") if isinstance(n.get(s),dict)]\n [w(c,k+1) for c in n.get(\"children\",[])]');w(d['root'])"` |
| İkiz yöntemi: katlanan ifadeyle aynı ifadenin değişkenli biçimini karşılaştır | sabitleri `DIM a AS I64 = …` değişkenlerine taşı, iki programı aynı motorda çalıştır; çıktılar eşit olmalı |
| Bir hata iletisini kaynakta bul | `Select-String -Path src\**\*.fbs -Pattern 'requires explicit cast'` |
| Ayrılmış sözcük çakışması (ör. `one`) | `DIM one AS I64` → `PARSER_STMT_FAIL reserved keyword`; test değişkeni adını değiştir |
| Yama tabanını doğrula (uygulamadan önce) | `Get-FileHash src\semantic\semantic_pass_tail.fbs -Algorithm SHA256` (beklenen `bf41503d…f0a76`) |
| Öneri dosyasını uygula (taban eşitse) | `Copy-Item ai_koordinasyon\gelen_yamalar\20261117_claude_S078_sabit_katlama\semantic_pass_tail.fbs.onerilen src\semantic\semantic_pass_tail.fbs` |
| Ret paketini altı motorda koş | `python tests\each_typed_20261116\run_assignment_rejections.py --compiler <uxb.exe> --manifest tests\s078_sabit_katlama\ret\cases.json --out build\s078_ret` |

## D. Wine altında Windows x64 derleme (18 Kasım)

| Komut | Amaç |
|---|---|
| `unset MALLOC_TRIM_THRESHOLD_ MALLOC_MMAP_THRESHOLD_ TMPDIR` | Wine'ı çökerten ortam değişkenlerini kaldır (`TMPDIR` asıl kök) |
| `export WINEPREFIX=/home/claude/.wine WINEDEBUG=-all` | Wine öneki ve sessiz log |
| `wine 'C:\fbc\fbc64.exe' -v -lang fb -gen gas64 -w all -exx -mt -t 65536 -O 2 -strip -x 'C:\uxbb\out\X.exe' 'C:\uxbb\src\wrappers\uxb_main_wrapper.bas'` | Codex V4 ile aynı argümanlarla Windows x64 uxb.exe derle |
| `bash tools/claude/wine_fbc_derle.sh uxb_cand.exe` | Yukarıdakinin betik hâli + SHA256 |
| `sha256sum out/X.exe` | Aday kimliği |
| `python3 uxb_wine_ret_kos.py <aday> tests/s078_sabit_katlama/ret` | Ret vakaları: beklenen mesaj + `all_diagnostics.json` kaynak satır/sütun kontrolü |
| `python3 uxb_wine_kos.py <aday> <test_klasoru>` | Pozitif testler AST/MIR/JS, `expected/*.txt` ile karşılaştır |
| `env -u DEGISKEN wine cmd /c echo ok` | Hangi ortam değişkeninin Wine'ı bozduğunu tek tek eleyerek bul |

Windows'ta yerel eşdeğer (Wine'sız): `tools\FreeBASIC-1.10.1-win64\fbc64.exe` aynı argümanlarla `cmd` içinde.
