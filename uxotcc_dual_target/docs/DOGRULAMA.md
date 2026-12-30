# Doğrulama Matrisi

| Kapı | Kanıt | Başarı ölçütü |
|---|---|---|
| Statik kaynak | `tests/static_contract_check.py` | Uydurma TASK/RAISE/PEEKQ yüzeyi yok |
| Lexer/parser/MIR | `tests/test_reference.py` | Altı örneğin doğru dönüş değeri |
| uXBasic parser | `uxb par` | exit 0 |
| uXBasic semantic | `uxb sem` | exit 0 ve JSON |
| uXBasic MIR | `uxb mir --mir-verify...` | verify PASS |
| Host x64 | `uxb bld` | `build/uxotcc.exe` |
| Çift çıktı | host koşusu | `.asm` ve `.wat` var |
| Win64 syntax | NASM | object oluşur |
| Native davranış | generated EXE | beklenen exit code |
| WAT syntax | `wat2wasm` | `.wasm` oluşur |
| WASM davranış | Wasmtime | `main` beklenen değer |

Bu ortamda ilk iki kapı çalıştırılmıştır. Kalan kapılar, kullanıcının güncel uXBasic derleyicisi ve Windows araç zincirinde çalıştırılmalıdır.
