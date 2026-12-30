
import os
from pathlib import Path
import time
import csv
import sys
from google import genai

# msvcrt kütüphanesi Windows'ta terminal klavye girişlerini canlı okumayı sağlar
if os.name == 'nt':
    import msvcrt

# ==================== KULLANICI AYARLARI ====================
TARANACAK_DIZIN = os.environ.get("UXB_INVENTORY_ROOT", str(Path(__file__).resolve().parents[1] / "src"))
CIKTI_KLASORU = os.environ.get("UXB_INVENTORY_OUTPUT", str(Path(__file__).resolve().parents[1] / "reports" / "ai_inventory"))

# 🚫 1. MADDE: TARANMASINI İSTEMEDİĞİNİZ KLASÖRLERİN LİSTESİ (IGNORE LIST)
# Buraya eklediğiniz klasörler ve altındaki hiçbir dosya yapay zekaya gönderilmez
ENGELLE_KLASORLER = ['.git', '.venv', '__pycache__', 'build', 'dist', 'node_modules', '.vscode']
# ============================================================

API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
if not API_KEY:
    raise SystemExit("GEMINI_API_KEY ortam degiskeni ayarlanmadi; anahtari kaynak koda yazmayin.")

client = genai.Client(api_key=API_KEY)
UZANTILAR = ('.asm', '.c', '.cpp', '.fbs', '.py', '.bas')

if not os.path.exists(CIKTI_KLASORU):
    os.makedirs(CIKTI_KLASORU)

csv_yolu = os.path.join(CIKTI_KLASORU, "proje_envanteri.csv")

# CSV Dosya kontrolü ve oluşturma
if not os.path.exists(csv_yolu):
    with open(csv_yolu, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["Dosya Adi", "Yol", "Dosya Amaci", "Kategori", "Kritik Yapilar", "Hatalar ve Riskler"])

# 🛑 2. MADDE: AKILLI BEKLEME VE KLAVYEDEN GÜVENLİ DURDURMA FONKSİYONU
def akilli_bekle(saniye_sure):
    print(f"⏱️ Kota koruması için {saniye_sure} saniye bekleniyor... (Durdurmak için klavyeden 'q' tuşuna basın)")
    for _ in range(int(saniye_sure)):
        time.sleep(1)
        # Windows işletim sisteminde klavyeden bir tuşa basıldı mı kontrolü
        if os.name == 'nt' and msvcrt.kbhit():
            tus = msvcrt.getch().decode('utf-8', errors='ignore').lower()
            if tus == 'q':
                print("\n🛑 Kullanıcı talebiyle program güvenli şekilde DURDURULDU!")
                sys.exit(0)

print(f"🚀 Gelişmiş Derin Analiz Başlıyor...\n💾 Tablo Çıktısı: {csv_yolu}\n" + "="*60)

for kok_dizin, klasorler, dosyalar in os.walk(TARANACAK_DIZIN):
    # 🚫 1. MADDE UYGULAMASI: Engellenen klasörleri tarama listesinden dinamik olarak çıkartıyoruz
    # os.walk mimarisinde 'klasorler' listesini yerinde değiştirmek alt dizinlere girmeyi engeller
    klasorler[:] = [k for k in klasorler if k not in ENGELLE_KLASORLER]
    
    if os.path.abspath(CIKTI_KLASORU) in os.path.abspath(kok_dizin):
        continue
        
    for dosya in dosyalar:
        if dosya.endswith(UZANTILAR) and dosya != "yapayzekaenvanter.py":
            dosya_yolu = os.path.join(kok_dizin, dosya)
            print(f"🔍 Okunuyor ve Analiz Ediliyor: {dosya}")
            
            try:
                kod_satirlari = []
                with open(dosya_yolu, "r", encoding="utf-8", errors="ignore") as f:
                    for i, satir in enumerate(f):
                        if i >= 2500:
                            kod_satirlari.append("\n... [DOSYA KESİLDİ] ...")
                            break
                        kod_satirlari.append(satir)
                
                kod_icerigi = "".join(kod_satirlari)
                
                prompt = f"""
                Aşağıdaki kaynak kod/not dosyasını derinlemesine analiz et.
                Dosya Adı: {dosya}
                
                Lütfen şu bilgileri kısa, net ve Türkçe olarak çıkar. Yanıtını tam olarak şu etiket başlıklarıyla ver:
                
                [DOSYA_AMACI]
                Bu dosya veya kod ne işe yarıyor, projedeki rolü nedir?
                [/DOSYA_AMACI]
                
                [OTOMATİK_KATEGORİ]
                Mantıklı bir üst kategori ve alt kategori üret. Örn: Assembly/Klavye, FreeBASIC/Grafik
                [/OTOMATİK_KATEGORİ]
                
                [KRİTİK_YAPILAR]
                Dosya büyük ya da küçük fark etmez; tüm değişken, veri yapısı, tablo, liste, dispatch, fonksiyon, prosedür, class, struct, enum, define, macro, label gibi tüm kritik yapıları ve isimleri listele. Amaç ve görevlerini yaz. Girdi ve çıktı değişkenlerini, veri yapılarını ve veri tiplerini belirle.
                [/KRİTİK_YAPILAR]
                
                [HATALAR_VE_RISKLER]
                Kod içindeki Syntax (sözdizimi), mantık hataları, veri tipi uyumsuzlukları, değişken adı kopmaları/uyumsuzlukları, tanımsız label çağrıları veya optimizasyon risklerini satır numarası belirterek listele. Hata yoksa 'Hata bulunamadı' yaz.
                [/HATALAR_VE_RISKLER]
                
                Dosya İçeriği (İlk 2500 Satır):
                {kod_icerigi}
                """
                
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt,
                )
                
                cevap = response.text
                
                def etiket_ici_al(metin, acis, kapanis):
                    try:
                        return metin.split(acis)[1].split(kapanis)[0].strip()
                    except:
                        return "Ayıklanamadı"

                dosya_amaci = etiket_ici_al(cevap, "[DOSYA_AMACI]", "[/DOSYA_AMACI]")
                kategori = etiket_ici_al(cevap, "[OTOMATİK_KATEGORİ]", "[/OTOMATİK_KATEGORİ]")
                kritik_yapilar = etiket_ici_al(cevap, "[KRİTİK_YAPILAR]", "[/KRİTİK_YAPILAR]")
                hatalar = etiket_ici_al(cevap, "[HATALAR_VE_RISKLER]", "[/HATALAR_VE_RISKLER]")
                
                with open(csv_yolu, "a", newline="", encoding="utf-8") as csv_file:
                    writer = csv.writer(csv_file)
                    writer.writerow([dosya, dosya_yolu, dosya_amaci, kategori, kritik_yapilar, hatalar])
                
                temiz_ad = dosya_yolu.replace(TARANACAK_DIZIN, "").replace("\\", "_").replace("/", "_").strip("_")
                with open(os.path.join(CIKTI_KLASORU, f"Rapor_{temiz_ad.replace('.', '_')}.txt"), "w", encoding="utf-8") as rf:
                    rf.write(cevap)
                    
                print(f"✅ CSV Satırı ve Detaylı Rapor Eklendi.")
                
                # 🛑 Yeni durdurulabilir akıllı bekleme fonksiyonunu çağırıyoruz
                akilli_bekle(13.0)
                print("-" * 40)
                
            except Exception as e:
                print(f"❌ {dosya} işlenirken hata oluştu: {str(e)}\n")

print("✨ Envanter işlemi tamamlandı! CSV dosyasını açıp filtreleyerek tüm hataları ve yapıları inceleyebilirsiniz.")
