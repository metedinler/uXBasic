import os
from pathlib import Path
import time
import csv
from google import genai

# ==================== KULLANICI AYARLARI ====================
TARANACAK_DIZIN = os.environ.get("UXB_INVENTORY_ROOT", str(Path(__file__).resolve().parents[1] / "src"))
CIKTI_KLASORU = os.environ.get("UXB_INVENTORY_OUTPUT", str(Path(__file__).resolve().parents[1] / "reports" / "ai_inventory"))
# ============================================================

API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
if not API_KEY:
    raise SystemExit("GEMINI_API_KEY ortam degiskeni ayarlanmadi; anahtari kaynak koda yazmayin.")

client = genai.Client(api_key=API_KEY)
UZANTILAR = ('.asm', '.c', '.cpp', '.fbs', '.txt', '.bas', '.md')

if not os.path.exists(CIKTI_KLASORU):
    os.makedirs(CIKTI_KLASORU)

csv_yolu = os.path.join(CIKTI_KLASORU, "proje_envanteri.csv")

# CSV Dosyasını hazırlıyoruz (Sorgulanabilir Yapı)
with open(csv_yolu, "w", newline="", encoding="utf-8") as csv_file:
    writer = csv.writer(csv_file)
    writer.writerow(["Dosya Adi", "Yol", "Dosya Amaci", "Kategori", "Kritik Yapilar", "Hatalar ve Riskler"])

print(f"🚀 Gelişmiş Analiz Başlıyor... CSV Çıktısı Buraya Gelecek: {csv_yolu}\n" + "="*60)

for kok_dizin, klasorler, dosyalar in os.walk(TARANACAK_DIZIN):
    if os.path.abspath(CIKTI_KLASORU) in os.path.abspath(kok_dizin):
        continue
        
    for dosya in dosyalar:
        if dosya.endswith(UZANTILAR) and dosya != "oto_analiz.py":
            dosya_yolu = os.path.join(kok_dizin, dosya)
            print(f"🔍 Derin Analiz Yapılıyor: {dosya}")
            
            try:
                # İstediğiniz gibi ilk 2500 satırı okuyacak şekilde yükseltildi
                kod_satirlari = []
                with open(dosya_yolu, "r", encoding="utf-8", errors="ignore") as f:
                    for i, satir in enumerate(f):
                        if i >= 2500:
                            kod_satirlari.append("\n... [DOSYA KESİLDİ] ...")
                            break
                        kod_satirlari.append(satir)
                
                kod_icerigi = "".join(kod_satirlari)
                
                # 1 ve 3. Maddelerdeki Gelişmiş Yeni Prompt Yapınız
                prompt = f"""
                Aşağıdaki kaynak kod/not dosyasını derinlemesine analiz et.
                Dosya Adı: {dosya}
                
                Lütfen şu bilgileri kısa, net ve Türkçe olarak çıkar. Yanıtını tam olarak şu başlıklarla ver:
                
                1. DOSYA AMACI: (Bu dosya veya kod ne işe yarıyor, projedeki rolü nedir?)
                2. OTOMATİK KATEGORİ: (Mantıklı bir üst kategori ve alt kategori üret. Örn: Assembly/Klavye, FreeBASIC/Grafik, Programlama Dili, derleyici/onislemci|lexer|parser|mir|ast|codegen|runtime) siniflandirmada ozgursun ancak gerceklikten sapma. (birlesik gorevliler icin ayri ayri belirt mir+semantik gibi.))
                3. KRİTİK YAPILAR: (Dosyadaki tüm değişken, veri yapısı, tablo, liste, dispatch, fonksiyon, prosedür, class, altprogram, struct, type, enum, define, macro, label yapılarını isimleriyle listele. Amaçlarını, girdi/çıktı değişkenlerini ve veri tiplerini belirt.)
                4. HATALAR VE RISKLER: (Kod içindeki Syntax (sözdizimi), mantık hataları, veri tipi uyumsuzlukları, değişken adı kopmaları, tanımsız label çağrıları veya optimizasyon risklerini satır numarası belirterek listele. Hata yoksa 'Hata bulunamadı' yaz. Potansiyel Riskler/İyileştirme Noktaları:**)
                5. Dosya Adi, Toplam Satir Sayisi
                Dosya İçeriği (İlk 2500 Satır):
                {kod_icerigi}
                """
                
                response = client.models.generate_content(
                    model='gemini-2.5-flash-lite', # Günlük 1000 istek hakkı verir
                    contents=prompt,
                )

                
                # response = client.models.generate_content(
                #     model='gemini-2.5-flash',
                #     contents=prompt,
                # )
                
                # CSV için Yapay Zeka yanıtını parçalıyoruz
                cevap = response.text
                
                def parcala(metin, baslik, sonraki_baslik=None):
                    try:
                        p1 = metin.split(baslik)[1]
                        if sonraki_baslik:
                            return p1.split(sonraki_baslik)[0].strip()
                        return p1.strip()
                    except:
                        return "Belirtilmedi"

                dosya_amaci = parcala(cevap, "1. DOSYA AMACI:", "2. OTOMATİK KATEGORİ:")
                kategori = parcala(cevap, "2. OTOMATİK KATEGORİ:", "3. KRİTİK YAPILAR:")
                kritik_yapilar = parcala(cevap, "3. KRİTİK YAPILAR:", "4. HATALAR VE RISKLER:")
                hatalar = parcala(cevap, "4. HATALAR VE RISKLER:")
                
                # CSV dosyasına canlı olarak satırı ekliyoruz
                with open(csv_yolu, "a", newline="", encoding="utf-8") as csv_file:
                    writer = csv.writer(csv_file)
                    writer.writerow([dosya, dosya_yolu, dosya_amaci, kategori, kritik_yapilar, hatalar])
                
                # Ayrıca metin raporunu da ayrı kaydetmeye devam ediyoruz
                temiz_ad = dosya_yolu.replace(TARANACAK_DIZIN, "").replace("\\", "_").replace("/", "_").strip("_")
                with open(os.path.join(CIKTI_KLASORU, f"Rapor_{temiz_ad.replace('.', '_')}.txt"), "w", encoding="utf-8") as rf:
                    rf.write(cevap)
                    
                print(f"✅ Rapor ve CSV satırı başarıyla eklendi.\n")
                time.sleep(4.5)
                
            except Exception as e:
                print(f"❌ {dosya} işlenirken hata: {str(e)}\n")

print("✨ Envanter işlemi tamamlandı! CSV dosyasını Excel veya VS Code ile açıp filtreleyerek inceleyebilirsiniz.")
