# Terminal komutları — UXB-PARSE-1 oturumu (2026-11-06)

| Komut | Amaç |
|---|---|
| `which fbc gcc python3` | Hangi derleyici/yorumlayıcı kurulu, yolunu göster. Çıktı yoksa kurulu değil. |
| `gcc -O2 -Wall -Wextra -std=c11 -D_DEFAULT_SOURCE uxb_parse.c test.c -o t -lm` | C çekirdeğini derle. `-Wall -Wextra`: tüm uyarılar; `-std=c11`: standart sabitle; `-D_DEFAULT_SOURCE`: `strncasecmp` bildirimini aç; `-lm`: matematik kütüphanesi (`isinf`, `NAN`). |
| `./t vectors.tsv` | Ortak vektör dosyasını C çekirdeğine koştur. Çıkış kodu 0 = hepsi geçti. |
| `./t vectors.tsv tr_TR.UTF-8` | Aynı testi Türkçe locale'de koştur (ondalık `,` tuzağı). Locale sistemde kurulu olmalı: `locale -a` ile bak. |
| `gcc -O0 nanbox_check.c -o nb -lm && ./nb` | NaN-boxing çakışma kanıtı. `-O0`: derleyicinin `-1/0`'ı sabite katlamasını engelle; `&&`: derleme başarılıysa çalıştır. |
| `grep -n "desen" dosya` | Dosyada deseni ara, satır numarasıyla (`-n`) yaz. |
| `sed -i 's/eski/yeni/' dosya` | Dosyada yerinde (`-i`) metin değiştir. |

## Windows 10'da (senin makinen)

| Komut | Amaç |
|---|---|
| `fbc -exx test_parse.bas` | FB çekirdeği + test programını derle. `-exx`: dizi sınırı ve null işaretçi denetimi açık (hata ayıklama). |
| `test_parse vectors.tsv` | FB çekirdeğini aynı vektörlerle koştur. C ile aynı sonucu vermek zorunda. |
| `echo %ERRORLEVEL%` | Son programın çıkış kodu (0 = geçti, 1 = başarısız). PowerShell'de: `$LASTEXITCODE` |
| `gcc -O2 -std=c11 uxb_parse.c test.c -o t.exe` | MinGW varsa C çekirdeğini Windows'ta da derle (`strncasecmp` MinGW'de mevcut). |
| `fc /b a.txt b.txt` | İki motorun çıktı dosyasını bayt bayt karşılaştır (Linux: `cmp`). |

## R2 oturumu (2026-11-06)

| Komut | Amaç |
|---|---|
| `grep -nE 'F128\|F80' dosya.md \| cut -c1-330` | Büyük belgede desenleri satır numarasıyla bul; `cut` satırı 330 karakterde keser (okunabilirlik). `-E`: genişletilmiş regex, `\|` = VEYA |
| `sed -n '1654,1700p' dosya.md` | Yalnız 1654–1700 arası satırları yaz (`-n` + `p`: seçili satırlar) |
| `python3 -c "from decimal import ..."` | 120 basamak kesin ondalıkla iki F64'ün orta noktasının hemen üstündeki sayıyı üret |
| `gcc dround.c -o dr -lquadmath && ./dr` | F128 (`__float128`) üzerinden geçişin çift yuvarlama hatasını ölç. `-lquadmath`: GCC'nin F128 kütüphanesi |
| `printf 'a\tb\n' >> vectors.tsv` | Dosya sonuna sekmeyle ayrılmış satır ekle (`>>` ekler, `>` siler-yazar) |

## Belge denetimi (2026-11-07)

| Komut | Amaç |
|---|---|
| `python3 -I - <<'EOF' ... zipfile ... EOF` | .docx dosyasını açıp (`docx` aslında zip) `word/document.xml` içindeki metni çıkar; `-I`: yalıtılmış kip, bulunduğu klasördeki dosyaları içe aktarmaz |
| `grep -ow -- "$t" dosya \| wc -l` | `-w`: tam sözcük (CHECK, CHECKED'i saymaz); `-o`: her eşleşmeyi ayrı satır yaz; `wc -l`: say |
| `while read -r t; do ... done < terms.txt` | Dosyadaki her satırı (terimi) sırayla işle |
| `grep -noE '@[A-Za-z_]+' f \| cut -d: -f2 \| sort \| uniq -c \| sort -rn` | Desene uyan her yazımı çıkar, kaç kez geçtiğini say, en çok geçenden sırala |

## TIP serisi paketleme (2026-11-18)

| Komut | Amaç |
|---|---|
| `grep -c $'\r$' dosya` | CRLF satır sayısı. `$'\r'` = satır başı karakteri. Toplam satırla eşitse dosya CRLF'tir; yama satır sonlarını bozmamalı. |
| `python3 -I build_p0p1a.py` | Kaynak `.js`'i üretilmiş `.fbs`'ten geri kur, düzenle, gerçek üreticiyi çalıştır. `edit()` her eski metnin tam 1 kez geçtiğini doğrular; 0 ya da 2 olursa durur ("CAPA HATASI"). |
| `R=s1 P1A=0 python3 -I build_p0p1a.py` | Ortam değişkeniyle aşamayı seç: `R` = hedef ağaç, `P1A=0` = yalnız P0. |
| `git diff --no-index --text a b > x.patch` | Git deposu olmadan iki klasörün yamasını üret. `--text`: CRLF ve UTF-8'i ikili sanmasın. |
| `git apply --check x.patch` | Yamayı yazmadan dene. Taban farklıysa hata verir, dosyaya dokunmaz. |
| `diff -r tchk s3 && echo ESIT` | İki klasör ağacını özyinelemeli karşılaştır; çıktı yoksa bayt eşit. |
| `node --check dosya.js` | JS'i çalıştırmadan yalnız sözdizimini denetle. |
| `node -e 'require("/tmp/js_full.js"); ...'` | Gerçek runtime'ı yükleyip `ux.builtin("ISNAN",[x])` gibi çağrıları tek satırda çalıştır. |
| `sha256sum dosya \| cut -c1-12` | Dosya özeti (ilk 12 hex). Taban/sonuç SHA tablosu için. |
| `cmp -s a b \|\| echo DEGISTI` | Sessiz karşılaştırma; farklıysa yaz. Cihazdan yeniden alınan dosyanın değişip değişmediğini görmek için. |
