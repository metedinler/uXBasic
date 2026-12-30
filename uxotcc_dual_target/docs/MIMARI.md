# Mimari Kararlar

## 1. “Zero-latency” ne anlama gelir?

Fiziksel olarak sıfır süre iddiası yoktur. Buradaki anlam, bütün C dosyasının bitmesini beklemeden bir fonksiyon tamamlandığı anda iki hedef çıktısının yazılmasıdır. Doğru teknik ifade **fonksiyon düzeyinde örtüşmeli/akışlı çift hedef üretimidir**.

## 2. EVENT neden WAT içinde değildir?

`EVENT`, `PIPE`, `SLOT`, `TRIGGER` ve `PARALEL` uXBasic ile yazılmış Windows x64 derleyici hostuna aittir. Hedef programın C semantiğine dahil değildir. WAT yalnız Tiny C fonksiyonlarının anlamını taşır.

## 3. Neden doğrudan JIT yok?

İlk üretim kapısı NASM object/EXE ve WAT/WASM’dir. Raw executable memory + pointer-call yolu:

- RW/RX bellek koruması,
- instruction-cache temizleme,
- tipli function-pointer çağrısı,
- hata yollarında kaynak temizliği

gerektirir. Bu özellikler mevcut uXBasic kaynak sözleşmesinde tam doğrulanmadan ana doğruluk yoluna alınmamıştır.

## 4. MIR neden düz?

Düz MIR, büyük AST nesne ağacını önler ve iki backendin aynı semantiği tüketmesini sağlar. Yapısal kontrol için `IF_BEGIN/ELSE/IF_END` ve `WHILE_BEGIN/WHILE_TEST/WHILE_END` kayıtları kullanılır. Böylece WAT’ın structured control flow gereksinimi korunurken x64 backend label üretir.

## 5. Paralel backend neden zorunlu değil?

Fonksiyon MIR’i küçüktür ve iki dosyaya ardışık yazım çok ucuzdur. Gerçek paralel backend için MIR’in iki görev arasında ömür ve sahiplik sözleşmesi gerekir. İlk sürümde küçük bellek ve deterministik doğruluk, gerçek OS-thread paralelliğinden daha önemlidir. `PARALEL` dış araç doğrulamalarında isteğe bağlı kullanılır.
