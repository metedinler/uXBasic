import argparse
import os
import time
from pathlib import Path
from google import genai

parser = argparse.ArgumentParser(description="Kaynak envanterini Gemini ile analiz et")
parser.add_argument("--root", default=str(Path(__file__).resolve().parents[1] / "src"))
parser.add_argument("--output", default=str(Path(__file__).resolve().parents[1] / "reports" / "ai_inventory"))
parser.add_argument("--model", default="gemini-2.5-flash")
args = parser.parse_args()

API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
if not API_KEY:
    raise SystemExit("GEMINI_API_KEY ortam degiskeni ayarlanmadi. Anahtari kaynak koda yazmayin.")
TARANACAK_DIZIN = str(Path(args.root).resolve())
CIKTI_KLASORU = str(Path(args.output).resolve())
client = genai.Client(api_key=API_KEY)

# FreeBASIC (.bas) ve Markdown (.md) uzantıları listeye eklendi
UZANTILAR = ('.asm', '.c', '.cpp', '.bas', '.txt', '.fbs', '.md')

# Çıktı klasörü yoksa otomatik oluşturulur
if not os.path.exists(CIKTI_KLASORU):
    os.makedirs(CIKTI_KLASORU)

print(f"🚀 Yapay Zeka Envanter Analizi Başlıyor...")
print(f"📁 Taranan Konum: {TARANACAK_DIZIN}")
print(f"💾 Rapor Konumu: {CIKTI_KLASORU}\n" + "="*50)

# Belirttiğiniz dizindeki tüm dosyaları tarıyoruz
for kok_dizin, klasorler, dosyalar in os.walk(TARANACAK_DIZIN):
    # Çıktı klasörünü tarama hedefinden uzak tutuyoruz
    if os.path.abspath(CIKTI_KLASORU) in os.path.abspath(kok_dizin):
        continue
        
    for dosya in dosyalar:
        if dosya.endswith(UZANTILAR) and dosya != "oto_analiz.py":
            dosya_yolu = os.path.join(kok_dizin, dosya)
            print(f"🔍 Okunuyor: {dosya}")
            
            try:
                # BÜYÜK DOSYA KORUMASI: Dosyayı satır satır okuyup ilk 500 satırını alıyoruz
                kod_satirlari = []
                with open(dosya_yolu, "r", encoding="utf-8", errors="ignore") as f:
                    for i, satir in enumerate(f):
                        if i >= 2500: # 2500 satırdan fazlasını belleğe alma
                            kod_satirlari.append("\n... [DOSYA ÇOK BÜYÜK OLDUĞU İÇİN GERİ KALANI GÜVENLİK NEDENİYLE KESİLDİ] ...")
                            break
                        kod_satirlari.append(satir)
                
                kod_icerigi = "".join(kod_satirlari)
                
                # Yapay zekaya gönderilecek akıllı Türkçe prompt
                prompt = f"""
                Aşağıdaki kaynak kod/not dosyasını analiz et.
                Dosya Adı: {dosya}
                
                Lütfen şu bilgileri kısa, net ve Türkçe olarak çıkar:
                1. DOSYA AMACI: (Bu dosya veya kod ne işe yarıyor, projedeki rolü nedir?)
                2. OTOMATİK KATEGORİ: (Örn: Assembly/Giriş-Çıkış, FreeBASIC/Grafik, Markdown/Belgelendirme gibi mantıklı bir üst kategori üret)
                3. KRİTİK FONKSiyonLAR/ETİKETLER/BAŞLIKLAR: (Kod içindeki önemli fonksiyonları, etiketleri veya döküman başlıklarını listele)
                4. DOSYA ICERIGI ; Dosya buyuk yada kucuk fark etmez tum degisken, veri yapisi, tablo, liste, dispatch, fonksiyon, prosedur, class, struct, enum, define, macro, label, baslik gibi tum kritik yapilari ve isimleri listele. Amac ve gorevlerini yaz. girdi ve cikti degisken ve veri yapilarini ve veri tiplerini belirle.
                5. 
                Dosya İçeriği (İlk 2500 Satır):
                {kod_icerigi}
                """
                
                # Hızlı ve güncel Gemini 2.5 Flash modeli
                response = client.models.generate_content(
                    model=args.model,
                    contents=prompt,
                )
                
                # Benzersiz rapor adı üretmek için dosya yolundaki çizgileri temizliyoruz
                temiz_ad = dosya_yolu.replace(TARANACAK_DIZIN, "").replace("\\", "_").replace("/", "_").strip("_")
                rapor_dosya_adi = f"Rapor_{temiz_ad.replace('.', '_')}.txt"
                rapor_yolu = os.path.join(CIKTI_KLASORU, rapor_dosya_adi)
                
                # Raporu dosyaya yazma
                with open(rapor_yolu, "w", encoding="utf-8") as rf:
                    rf.write(f"=== {dosya} ANALİZ RAPORU ===\n")
                    rf.write(f"Tam Yol: {dosya_yolu}\n")
                    rf.write("="*40 + "\n\n")
                    rf.write(response.text)
                
                print(f"✅ Rapor OLUŞTURULDU -> {rapor_dosya_adi}\n")
                
                # Ücretsiz API sınırını (Dakikada 15 istek) aşmamak için 4.5 saniye mola
                time.sleep(4.5)
                
            except Exception as e:
                print(f"❌ {dosya} analizinde hata oluştu: {str(e)}\n")

print("✨ İşlem Tamamlandı! Tüm analiz raporlarınızı belirlediğiniz çıktı klasöründen inceleyebilirsiniz.")
