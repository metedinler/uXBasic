import os
from pathlib import Path
import time
import csv
import sys
from google import genai
from openai import OpenAI
import re

if os.name == 'nt':
    import msvcrt

# ==================== 🎛️ PLATFORM VE ANAHTAR AYARLARI ====================
# 🔄 HANGİ PLATFORMU KULLANMAK İSTİYORSANIZ ONUN ADINI YAZIN: "GEMINI", "GROQ" veya "OPENROUTER"
AKTIF_PLATFORM = "OPENROUTER"

GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GROQ_KEY = os.environ.get("GROQ_API_KEY", "").strip()
OPENROUTER_KEY = os.environ.get("OPENROUTER_API_KEY", "").strip()
_required_keys = {"GEMINI": GEMINI_KEY, "GROQ": GROQ_KEY, "OPENROUTER": OPENROUTER_KEY}
if not _required_keys.get(AKTIF_PLATFORM, ""):
    raise SystemExit(f"{AKTIF_PLATFORM} API anahtari ortam degiskeninde ayarlanmadi; anahtari kaynak koda yazmayin.")
#AKTIF_PLATFORM = "GEMINI" 

# 🔑 Aldığınız API anahtarlarını ilgili alanlara yapıştırın:

TARANACAK_DIZIN = os.environ.get("UXB_INVENTORY_ROOT", str(Path(__file__).resolve().parents[1] / "src"))
CIKTI_KLASORU = os.environ.get("UXB_INVENTORY_OUTPUT", str(Path(__file__).resolve().parents[1] / "reports" / "ai_inventory"))
ENGELLE_KLASORLER = ['.git', '.venv', '__pycache__', 'build', 'dist', 'node_modules',
                        '.vscode', '.codex', 'venv', 'env', 'bin', 'obj',
                        'debug', 'release', '_retired' , '_work']
# =========================================================================

# 🤖 Platform İstemcilerini ve Model İsimlerini Yapılandırıyoruz
if AKTIF_PLATFORM == "GEMINI":
    # HTTP v1 sabitlemesi ile 404/400 hataları engellendi
    client = genai.Client(api_key=GEMINI_KEY, http_options={'api_version': 'v1'})
    MODEL_ADI = "gemini-2.5-flash"
    BEKLEME_SURESI = 13.0 # Google'ın dakikada 5 istek kotası koruması
elif AKTIF_PLATFORM == "GROQ":
    client = OpenAI(base_url="https://groq.com", api_key=GROQ_KEY)
    MODEL_ADI = "llama-3.1-70b-versatile"
    BEKLEME_SURESI = 4.0 # Groq çok hızlıdır, 4 saniye yeterlidir
elif AKTIF_PLATFORM == "OPENROUTER":
    # OpenRouter'a oluşturduğunuz Guardrail profilini ve güvenliği bildiriyoruz
    client = OpenAI(
        base_url="https://openrouter.ai", 
        api_key=OPENROUTER_KEY,
        default_headers={
            "HTTP-Referer": "https://localhost", # Zorunlu yerel referans sitesi
            "X-Title": "uxbasiC Compiler Analyzer" # Güvenlik panelinde görünecek adınız
        }
    )
    MODEL_ADI = "qwen/qwen3-coder:free" # Günde 500+ istek hakkı olan uzman kod modeli
    BEKLEME_SURESI = 4.0

# elif AKTIF_PLATFORM == "OPENROUTER":
#     client = OpenAI(base_url="https://openrouter.ai", api_key=OPENROUTER_KEY)
#     MODEL_ADI = "qwen/qwen3-coder:free" # Tablonuzdaki ücretsiz uzman kod modeli
#     BEKLEME_SURESI = 4.0

UZANTILAR = ('.asm', '.c', '.cpp', '.bas', '.fbs')

if not os.path.exists(CIKTI_KLASORU):
    os.makedirs(CIKTI_KLASORU)

csv_yolu = os.path.join(CIKTI_KLASORU, "proje_envanteri.csv")

if not os.path.exists(csv_yolu):
    with open(csv_yolu, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["Dosya Adi", "Yol", "Dosya Amaci", "Kategori", "Kritik Yapilar", "Hatalar ve Riskler"])

def akilli_bekle(saniye_sure):
    print(f"⏱️ Kota koruması için {saniye_sure} saniye bekleniyor... (Durdurmak için 'q' tuşuna basın)")
    for _ in range(int(saniye_sure * 2)):
        time.sleep(0.5)
        if os.name == 'nt' and msvcrt.kbhit():
            tus = msvcrt.getch().decode('utf-8', errors='ignore').lower()
            if tus == 'q':
                print("\n🛑 Kullanıcı talebiyle program güvenli şekilde DURDURULDU!")
                sys.exit(0)

print(f"🚀 [AKTİF PLATFORM: {AKTIF_PLATFORM}] - Derin Analiz Başlıyor...\n💾 Tablo Çıktısı: {csv_yolu}\n" + "="*60)

for kok_dizin, klasorler, dosyalar in os.walk(TARANACAK_DIZIN):
    klasorler[:] = [k for k in klasorler if k not in ENGELLE_KLASORLER]
    
    if os.path.abspath(CIKTI_KLASORU) in os.path.abspath(kok_dizin):
        continue
        
    for dosya in dosyalar:
        if dosya.endswith(UZANTILAR) and dosya != "yapayzekaenvanter.py":
            dosya_yolu = os.path.join(kok_dizin, dosya)
            
            temiz_ad = dosya_yolu.replace(TARANACAK_DIZIN, "").replace("\\", "_").replace("/", "_").strip("_")
            rapor_adi = f"Rapor_{temiz_ad.replace('.', '_')}.txt"
            rapor_yolu = os.path.join(CIKTI_KLASORU, rapor_adi)
            
            if os.path.exists(rapor_yolu):
                print(f"⏭️  Zaten Analiz Edilmiş (Atlanıyor): {dosya}")
                continue
                
            print(f"🔍 Okunuyor ve Derin Analiz Ediliyor: {dosya}")
            
            try:
                kod_satirlari = []
                with open(dosya_yolu, "r", encoding="utf-8", errors="ignore") as f:
                    for i, satir in enumerate(f):
                        if i >= 4500:
                            kod_satirlari.append("\n... [DOSYA KESİLDİ] ...")
                            break
                        kod_satirlari.append(satir)
                
                kod_icerigi = "".join(kod_satirlari)
                
                # İstenen kurallara (a, b, c, d, e maddelerine) sahip prompt şablonu
                prompt = f"""
                Aşağıdaki kaynak kod/not dosyasını derinlemesine analiz et.
                Dosya Adı: {dosya}
                
                Yanıt verirken tam olarak aşağıdaki başlık biçimlendirmelerine, kalın yazım kurallarına (markdown) ve şablona BİREBİR uyacaksın:
                
                `{dosya}` dosyasının analizi:
                
                ---
                
                [START_DOSYA_AMACI]
                ### 1. DOSYA AMACI:
                Dosyanın projedeki rolü, ana görev ve amacı hakkında detaylı Türkçe bilgi ver.
                Metin içinde geçen teknik kısaltmalar varsa (Örn: AST, MIR, CLI, WASM, CPU vb.) yanlarına parantez içinde mutlaka Türkçe anlamlarını yaz (Örn: AST (Soyut Sözdizimi Ağacı)).
                [/END_DOSYA_AMACI]
                
                [START_OTOMATİK_KATEGORİ]
                ### 2. OTOMATİK KATEGORİ:
                *   **Üst Kategori:** Üst başlık adı
                *   **Alt Kategori:** Alt başlık adları (aralarına | koyarak çeşitlendir)
                [/END_OTOMATİK_KATEGORİ]
                
                [START_KRİTİK_YAPILAR]
                ### 3. KRİTİK YAPILAR:
                Dosyadaki tüm değişken, veri yapısı, tablo, liste, dispatch, fonksiyon, prosedür, class, struct, enum, define, macro, label yapılarını ve isimlerini liste halinde dök.
                Her yapıyı kalın harflerle `*   **` kalıbıyla başlat. Alt maddelerinde Tip, Amaç, Girdi/Çıktı veya Üyeler bilgilerini birebir ver.
                [/END_KRİTİK_YAPILAR]
                
                [START_HATALAR_VE_RISKLER]
                ### 4. HATALAR VE RISKLER:
                *   **Hata durumu:** Kod içindeki Syntax, mantık hataları, veri tipi uyumsuzlukları, değişken adı kopmaları/uyumsuzluklarını satır numarası vererek yaz. Hata yoksa tam olarak '*   **Hata bulunamadı.**' ifadesini kullan.
                *   **Optimizasyon Riskleri/Dikkat Edilmesi Gerekenler:** Varsa performans veya bellek risklerini yaz.
                [/END_HATALAR_VE_RISKLER]
                
                Dosya İçeriği (İlk 4500 Satır):
                {kod_icerigi}
                """
                
                # 🔄 Ortak API Çağrı Mekanizması
                if AKTIF_PLATFORM == "GEMINI":
                    response = client.models.generate_content(model=MODEL_ADI, contents=prompt)
                    cevap = response.text
                else:
                    # Groq ve OpenRouter için OpenAI standart döngüsü tetikleniyor
                    response = client.chat.completions.create(
                        model=MODEL_ADI,
                        messages=[{"role": "user", "content": prompt}]
                    )
                    cevap = response.choices[0].message.content
                
                def etiket_ici_al(metin, acis, kapanis, varsayilan_baslik):
                    try:
                        icerik = metin.split(acis)[1].split(kapanis)[0].strip()
                        return icerik.replace(varsayilan_baslik, "").strip()
                    except:
                        return "Ayıklanamadı"

                dosya_amaci = etiket_ici_al(cevap, "[START_DOSYA_AMACI]", "[/END_DOSYA_AMACI]", "### 1. DOSYA AMACI:")
                kategori = etiket_ici_al(cevap, "[START_OTOMATİK_KATEGORİ]", "[/END_OTOMATİK_KATEGORİ]", "### 2. OTOMATİK KATEGORİ:")
                kritik_yapilar = etiket_ici_al(cevap, "[START_KRİTİK_YAPILAR]", "[/END_KRİTİK_YAPILAR]", "### 3. KRİTİK YAPILAR:")
                hatalar = etiket_ici_al(cevap, "[START_HATALAR_VE_RISKLER]", "[/END_HATALAR_VE_RISKLER]", "### 4. HATALAR VE RISKLER:")
                
                temiz_cevap = cevap.replace("[START_DOSYA_AMACI]", "").replace("[/END_DOSYA_AMACI]", "")\
                                  .replace("[START_OTOMATİK_KATEGORİ]", "").replace("[/END_OTOMATİK_KATEGORİ]", "")\
                                  .replace("[START_KRİTİK_YAPILAR]", "").replace("[/END_KRİTİK_YAPILAR]", "")\
                                  .replace("[START_HATALAR_VE_RISKLER]", "").replace("[/END_HATALAR_VE_RISKLER]", "")
                
                with open(rapor_yolu, "w", encoding="utf-8") as rf:
                    rf.write(temiz_cevap)
                
                with open(csv_yolu, "a", newline="", encoding="utf-8") as csv_file:
                    writer = csv.writer(csv_file)
                    writer.writerow([dosya, dosya_yolu, dosya_amaci, kategori, kritik_yapilar, hatalar])
                    
                print(f"✅ Rapor ve CSV Satırı Başarıyla Eklendi.")
                akilli_bekle(BEKLEME_SURESI)
                print("-" * 40)
                
            except Exception as e:
                print(f"❌ {dosya} işlenirken hata oluştu: {str(e)}")
                akilli_bekle(5.0)
                print("-" * 40)

print("✨ İşlem tamamlandı! Seçtiğiniz platform projenizi başarıyla taradı.")
