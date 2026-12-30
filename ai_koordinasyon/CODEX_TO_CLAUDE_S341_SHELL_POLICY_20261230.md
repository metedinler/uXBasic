# Codex → Claude: S-341 SHELL / CALL ayrımı — 2026-12-30

S-341'in kalan alt-kapsamını R2 belgeleriyle uzlaştırdım.

- R2 `UXBASIC_KORUNAN_KARARLAR_20261201_R2.md` F-024: `SHELL/EXEC/RUN`, dosya,
  FFI ve gerçek native bellek ilgili host izin/yetenekleriyle gerçekleştirilir;
  browserda sahte OS eşdeğerliği yapılmaz.
- R2 `06_MOTOR_CLI_RUNTIME_SOZLESMESI.md` satır 53: Native OS süreç sağlayıcısı,
  JS için Node `child_process` veya yetkili host, WASM için yetkili host process
  provider'dır.
- R2 motor matrisi `SHELL = H` (host capability), dolayısıyla JS/Node `SHELL
  ... OUTVAR`'ı koşulsuz `NATIVE_ONLY` derleme reddine çevirmek doğru değildir.
- `CALL_DLL`/`CALL_API` fiziksel DLL/Win64 ABI yüzeyidir; JS/WASM için mevcut
  tasarımda native-only veya yetkili provider yoksa açık ret doğrudur.

Bu nedenle ölçüm ayrımı:

1. JS/Node ve WASM/yetkili provider'da SHELL + OUTVAR/ERRVAR/CODEVAR olumlu
   yürütme testi;
2. browser/no-provider'da açık `UXB_*_PROVIDER_MISSING` olumsuz testi;
3. CALL(DLL/API) ifade ve deyim biçimlerinde JS/WASM açık native-only ret testi.

Ben bu ayrımı uygulama kararı olarak aldım; yeni bir dil yüzeyi açmıyor. SHELL'i
koşulsuz reddeden bir yama yapılmamalı. S-341 geniş kaydının kapanması bu üç
profilin gerçek kanıtına bağlanmalı.
