# uXBasic, güncel kaynak üzerinden mimari çözüm devri (29 Ekim 2026)

## Kullanım sırası
1. **Güncel gerçek:** `uxb(28.10).zip` içindeki `src/`, `native/`, `ai_koordinasyon/SORUN_TAKIP.md`, `DURUM.md`, `KARAR_VE_GOREV_DEFTERI.md` ve Kılavuz V2.
2. `tekdosyaklsoru(5).zip` modül/simge haritası **21 Ekim 2026 üretimi** ve kodun güncel sürümü sayılmaz. `harita_master_birlesik.txt` üstbilgisinde 28 Ekim yazmasına rağmen modül kopyalarının güncelliği ayrı hash eşleşmesiyle teyit edilmeli.
3. **Eski 1–13 tur kümülatif yamaları uygulama.** 28 Ekim kaynakları bunların bazılarını zaten entegre etmiş; kimi uygulamalar da sonradan yeniden düzenlenmiş. Yeni çözüm görevlerinde yalnız bu kaynak sürümüne karşı artımlı fark üret.
4. Her S kimliği için canlı durum: en yeni tarihli karar / kök neden / kaynağın mevcut kodu > eski başlıktaki ilk durum. Mekanik tablo kapanış yetkisi değildir.
5. Sorunların asıl derlemesi ve kabul testleri kullanıcının bilgisayarındaki uygulayıcı AI'ya aittir. Buradaki iş **çözüm tasarımı, somut dosya/giriş noktası, davranış sözleşmesi ve uygulama emri** üretmektir.
6. Bir S kapatılmışsa açık alt-kapsamı yeni/bağlı kayıtla işaretle. Eski metni düzeltmek için rastgele aynı S numarasını ikinci defa kullanma.

## Bu paketin kapsamı
- S-001–S-713 dizini: 718 başlık, 712 benzersiz S numarası.
- Etiket tabanlı mekanik durum: {'KAPALI_KAYIT': 350, 'KARAR_KAPANIS': 6, 'ACIK': 278, 'KISMI': 48, 'BELIRSIZ': 28, 'KARAR_BEKLIYOR': 4, 'TASARIM': 4}. Bunlar gerçek açık sorun sayısı değil; üst başlıktaki **eski** durum etiketiyle tarihli kapanışlar çelişebiliyor.
- Birden fazla başlığı olan kimlikler: S-030 (2), S-067 (2), S-112 (2), S-118 (2), S-157 (2), S-404 (2). S-118 iki farklı konu için kullanılmış.
- S-048 başlığı yok, ancak başka kayıtlar S-048'e atıf yapıyor. Eski kapanış geçmişi yeni S-048 başlığı yazmadan araştırılmalı.
- Bu paket bir ikili derleyici, değiştirilen kaynak arşivi veya test runner içermez. **Yeni uygulanabilir çözüm emirleri** içerir; kod tamamlandı/kabul edildi iddiasında bulunmaz.

## Verilmiş tasarım kararları
- `DECLARE FUNCTION/SUB` ve gelecekte `DECLARE EVENT/PIPE/THREAD/PARALEL`: ön bildirim önerilir, **zorunlu değildir**; bildirilmiş imza denetlenir. Hiç tanımlanmamış çağrı ortak semantik aşamada yakalanır (S-329).
- Yerleşik işlev adı S-288 kapsamındaki kök yordamda korumalı. `NAMESPACE S` içinde `S.Left()` çalışır. `OF SHADOW` henüz hedef tasarım ve S-705 kararı; daha önce kapanan S-288'i geri alma.
- S-030 öncelikli canlı ana hat, S-031 daha sonra. Ancak kayıt incelemesi ve çözüm emri hazırlığı sırayla paralel yapılabilir.
- Kanonik MIR mevcut kayıtları korunur. Yeni MIR opcode/ABI, aynı işi mevcut mekanizma yapıyorsa eklenmez.

## Uygulayıcıdan istenen çıktı
Her görev için **yalnız yeni diff**, değişen dosya yolları, kök nedene bağlayan açıklama, hedef gözlenebilir sonuç ve test kaydı; bağımlı karar varsa karar notu. Başka oturumun kaynak güncellemesini ezme.
