import os
from pathlib import Path
import time
from google import genai

# 🔥 ALDIĞINIZ API ANAHTARINI BURAYA YAZIN

# Yapay zeka istemcisini başlatıyoruz
API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
if not API_KEY:
    raise SystemExit("GEMINI_API_KEY ortam degiskeni ayarlanmadi; anahtari kaynak koda yazmayin.")

client = genai.Client(api_key=API_KEY)

# Analiz edilecek dosya türleri (İstediğinizi ekleyip çıkarabilirsiniz)
UZANTILAR = ('.asm', '.c', '.cpp', '.pas', '.txt', '.md', '.py', '.json', '.xml', '.ini', '.bas', 'fbc')

# Çıktıların toplanacağı izole merkez klasör
CIKTI_KLASORU = "_YapayZeka_Envanter_"
if not os.path.exists(CIKTI_KLASORU):
    os.makedirs(CIKTI_KLASORU)

print("🚀 Otomatik Yapay Zeka Envanter Analizi Başlıyor...\n")

# Bulunduğumuz klasördeki tüm dosyaları ve alt klasörleri tarıyoruz
for kok_dizin, klasorler, dosyalar in os.walk("."):
    # Kendi oluşturduğumuz çıktı klasörünü taramamak için atlıyoruz
    if CIKTI_KLASORU in kok_dizin:
        continue
        
    for dosya in dosyalar:
        if dosya.endswith(UZANTILAR) and dosya != "oto_analiz.py":
            dosya_yolu = os.path.join(kok_dizin, dosya)
            print(ini_mesaji := f"🔍 Analiz ediliyor: {dosya_yolu}")
            
            try:
                # Dosya içeriğini okuyoruz
                with open(dosya_yolu, "r", encoding="utf-8", errors="ignore") as f:
                    kod_icerigi = f.read()
                
                # Yapay zekaya göndereceğimiz akıllı talimat (Prompt)
                prompt = f"""
                Aşağıdaki kaynak kod dosyasını analiz et.
                Dosya Adı: {dosya}
                
                Lütfen şu bilgileri kısa, net ve Türkçe olarak çıkar:
                1. DOSYA AMACI: (Bu kod ne işe yarıyor, ana işlevi nedir?)
                2. OTOMATİK KATEGORİ: (Örn: Assembly/Klavye Girişleri, C/Oyun Motoru, Notlar/Derleme Adımları gibi mantıklı bir kategori başlığı üret)
                3. KRİTİK FONKSİYONLAR/ETİKETLER: (Kod içindeki önemli fonksiyon veya etiketleri listele)
                
                Analiz edilecek kod:
                {kod_icerigi}
                """
                
                # Ücretsiz sınırlara takılmamak için hafif ve hızlı Gemini 2.5 Flash modelini kullanıyoruz
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt,
                )
                
                # Rapor dosyasının adını hazırlıyoruz
                rapor_dosya_adi = f"{dosya.replace('.', '_')}_rapor.txt"
                rapor_yolu = os.path.join(CIKTI_KLASORU, rapor_dosya_adi)
                
                # Sonucu rapor dosyasına yazıyoruz
                with open(rapor_yolu, "w", encoding="utf-8") as rf:
                    rf.write(f"=== {dosya} ANALİZ RAPORU ===\n")
                    rf.write(f"Orijinal Konum: {dosya_yolu}\n\n")
                    rf.write(response.text)
                
                print(f"✅ Rapor Hazırlandı: {rapor_yolu}\n")
                
                # Ücretsiz API kısıtlamasına (dakikada 15 istek) takılmamak için 4 saniye bekliyoruz
                time.sleep(4)
                
            except Exception as e:
                print(f"❌ {dosya} analiz edilirken hata oluştu: {str(e)}\n")

print("✨ Tüm dosyalar başarıyla analiz edildi! '_YapayZeka_Envanter_' klasörünü inceleyebilirsiniz.")
