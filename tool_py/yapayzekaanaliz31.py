

import os
from pathlib import Path
import time
import csv
import sys
import re
from google import genai
from openai import OpenAI

if os.name == 'nt':
    import msvcrt

# ==================== 🎛️ PLATFORM VE ANAHTAR AYARLARI ====================
AKTIF_PLATFORM = "OPENROUTER"  # "GEMINI", "GROQ" veya "OPENROUTER"

GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GROQ_KEY = os.environ.get("GROQ_API_KEY", "").strip()
OPENROUTER_KEY = os.environ.get("OPENROUTER_API_KEY", "").strip()
_required_keys = {"GEMINI": GEMINI_KEY, "GROQ": GROQ_KEY, "OPENROUTER": OPENROUTER_KEY}
if not _required_keys.get(AKTIF_PLATFORM, ""):
    raise SystemExit(f"{AKTIF_PLATFORM} API anahtari ortam degiskeninde ayarlanmadi; anahtari kaynak koda yazmayin.")

# 🔑 API anahtarlarınız (Boş kalmaması için "" eklendi)

TARANACAK_DIZIN = os.environ.get("UXB_INVENTORY_ROOT", str(Path(__file__).resolve().parents[1] / "src"))
CIKTI_KLASORU = os.environ.get("UXB_INVENTORY_OUTPUT", str(Path(__file__).resolve().parents[1] / "reports" / "ai_inventory"))
ENGELLE_KLASORLER = ['.git', '.venv', '__pycache__', 'build', 'dist', 'node_modules',
                        '.vscode', '.codex', 'venv', 'env', 'bin', 'obj',
                        'debug', 'release', '_retired' , '_work']
# =========================================================================

# 🤖 Platform İstemcileri ve URL Düzeltmeleri Yapılandırılıyor
if AKTIF_PLATFORM == "GEMINI":
    client = genai.Client(api_key=GEMINI_KEY, http_options={'api_version': 'v1'})
    MODEL_ADI = "gemini-2.5-flash"
    BEKLEME_SURESI = 13.0 
elif AKTIF_PLATFORM == "GROQ":
    # Groq resmi API URL yapısı düzeltildi
    client = OpenAI(base_url="https://api.groq.com/openai/v1", api_key=GROQ_KEY)
    MODEL_ADI = "llama-3.1-70b-versatile"
    BEKLEME_SURESI = 4.0 
elif AKTIF_PLATFORM == "OPENROUTER":
    # OpenRouter resmi API URL yapısı düzeltildi
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1", 
        api_key=OPENROUTER_KEY,
        default_headers={
            "HTTP-Referer": "https://localhost", 
            "X-Title": "uxbasiC Compiler Analyzer" 
        }
    )
    MODEL_ADI = "qwen/qwen3-coder:free" 
    BEKLEME_SURESI = 4.0

# İstediğiniz özel uzantı filtreleri
UZANTILAR = ('.asm', '.c', '.cpp', '.bas', '.fbs')

if not os.path.exists(CIKTI_KLASORU):
    os.makedirs(CIKTI_KLASORU)

csv_yolu = os.path.join(CIKTI_KLASORU, "proje_envanteri.csv")

# Yeni gelişmiş sütun yapısına göre başlıklar kontrol ediliyor
if not os.path.exists(csv_yolu):
    with open(csv_yolu, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow([
            "Dosya Adi", "Yol", "Dosya Amaci", "Ust Kategori", 
            "Alt Kategori 1", "Alt Kategori 2", "Alt Kategori 3", 
            "Dil ve Syntax", "Kritik Yapilar", "Hatalar ve Oneriler"
        ])

def etiket_ici_al(metin, acis, kapanis):
    try:
        if acis in metin and kapanis in metin:
            return metin.split(acis)[1].split(kapanis)[0].strip()
        return "Ayıklanamadı"
    except:
        return "Ayıklanamadı"

def kategorileri_ayir(kategori_metni):
    ust_kat, alt1, alt2, alt3 = "Belirtilmedi", "Belirtilmedi", "Belirtilmedi", "Belirtilmedi"
    if not kategori_metni or kategori_metni == "Ayıklanamadı":
        return ust_kat, alt1, alt2, alt3
    try:
        # Markdown yıldızları ve köşeli parantezleri temizlemek için regex güncellendi
        ust_match = re.search(r"Üst Kategori:\s*\*?\s*\[?([^\]\n*]+)\]?", kategori_metni, re.IGNORECASE)
        if ust_match:
            ust_kat = ust_match.group(1).strip()
            
        alt_match = re.search(r"Alt Kategori:\s*\*?\s*(.*)", kategori_metni, re.IGNORECASE)
        if alt_match:
            alt_ham = alt_match.group(1).strip("* ").strip()
            parcalar = [p.strip().strip("[]* ") for p in alt_ham.split("|")]
            if len(parcalar) > 0: alt1 = parcalar[0]
            if len(parcalar) > 1: alt2 = parcalar[1]
            if len(parcalar) > 2: alt3 = parcalar[2]
    except:
        pass
    return ust_kat, alt1, alt2, alt3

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

                prompt = f"""
                Aşağıdaki kaynak kod/not dosyasını derinlemesine analiz et. Bu bir derleyici veya dil işleme sistemine ait bir koddur.
                Dosya Adı: {dosya}
                
                Yanıtını tam olarak belirtilen etiketler arasında ver. CSV'ye ayrıştırılabilir olması için etiket biçimlendirmelerine kesinlikle uy.
                
                [START_DOSYA_AMACI]
                Bu dosyanın projedeki rolü nedir? Ne işe yarar? Yeni başlayan birinin anlayacağı sade bir dilde açıkla. 
                İçinde geçen teknik kısaltmalara (AST, MIR, CLI vb.) parantez içinde Türkçe anlamlarını ekle.
                [/END_DOSYA_AMACI]
                
                [START_OTOMATİK_KATEGORİ]
                ŞU FORMATI BİREBİR KULLAN:
                * **Üst Kategori:** [Üst Başlık]
                * **Alt Kategori:** [Alt Başlık 1] | [Alt Başlık 2] | [Alt Başlık 3]
                [/END_OTOMATİK_KATEGORİ]
                
                [START_DIL_VE_SYNTAX]
                Bu kodun inşa ettiği/hedeflediği dilin (Domain Specific Language - DSL) veya çalışma ortamının özelliklerini çıkar:
                1. Kullanılan Anahtar Kelimeler (Keywords) ve komutlar.
                2. Operatörler (Matematiksel, mantıksal, atama vb.).
                3. Veri Tipleri (Int, String, Float, özel tipler vb.).
                4. Veri Yapıları (Array, Struct, List vb.).
                5. Temel Sözdizimi (Syntax) kuralları ve dış kütüphane (import/include) kullanım biçimleri.
                [/END_DIL_VE_SYNTAX]
                
                [START_KRİTİK_YAPILAR]
                Dosyadaki tüm değişken, fonksiyon, prosedür, class, struct, enum, define, macro yapılarını listele.
                Her yapı için: Tipi, Amacı, Girdi/Çıktı değerleri ve Üyeleri (varsa) belirt.
                [/END_KRİTİK_YAPILAR]
                
                [START_HATALAR_VE_ONERILER]
                Kodu incele ve şu kurallara göre yaz:
                - Eğer sözdizimi (syntax), mantık, veri tipi uyumsuzluğu veya tanımsız değişken gibi bir hata varsa; satır numarasını ve hatayı yaz. ALTINA KESİNLİKLE "Öneri:" başlığıyla bu hatanın nasıl tamir edilmesi gerektiğini adım adım açıkla.
                - Eğer performans, bellek veya mimari bir risk varsa; riski açıkla ve "Öneri:" başlığıyla nasıl optimize edilmesi gerektiğini belirt.
                - Hata ve risk hiç yoksa tam olarak "Hata bulunamadı." yaz.
                [/END_HATALAR_VE_ONERILER]
                
                Dosya İçeriği (İlk 4500 Satıra Kadar):
                {kod_icerigi}
                """
                
                # Ortak API İstek Dağıtıcısı
                if AKTIF_PLATFORM == "GEMINI":
                    response = client.models.generate_content(model=MODEL_ADI, contents=prompt)
                    cevap = response.text
                else:
                    response = client.chat.completions.create(
                        model=MODEL_ADI,
                        messages=[{"role": "user", "content": prompt}]
                    )
                    if hasattr(response, 'choices') and len(response.choices) > 0:
                        # HATA DÜZELTİLDİ: .choices[0].message.content hiyerarşisi sağlandı
                        cevap = response.choices[0].message.content
                    else:
                        cevap = str(response)
                
                # Etiket ayıklama mantığı
                dosya_amaci = etiket_ici_al(cevap, "[START_DOSYA_AMACI]", "[/END_DOSYA_AMACI]")
                kategori_ham = etiket_ici_al(cevap, "[START_OTOMATİK_KATEGORİ]", "[/END_OTOMATİK_KATEGORİ]")
                dil_syntax = etiket_ici_al(cevap, "[START_DIL_VE_SYNTAX]", "[/END_DIL_VE_SYNTAX]")
                kritik_yapilar = etiket_ici_al(cevap, "[START_KRİTİK_YAPILAR]", "[/END_KRİTİK_YAPILAR]")
                hatalar_oneriler = etiket_ici_al(cevap, "[START_HATALAR_VE_ONERILER]", "[/END_HATALAR_VE_ONERILER]")
                
                ust_kat, alt1, alt2, alt3 = kategorileri_ayir(kategori_ham)
                
                # HATA DÜZELTİLDİ: Satır devam ettirme karakterleri (\) eklendi ve girintileme düzeltildi
                temiz_cevap = cevap.replace("[START_DOSYA_AMACI]", "").replace("[/END_DOSYA_AMACI]", "") \
                                    .replace("[START_OTOMATİK_KATEGORİ]", "").replace("[/END_OTOMATİK_KATEGORİ]", "") \
                                    .replace("[START_DIL_VE_SYNTAX]", "").replace("[/END_DIL_VE_SYNTAX]", "") \
                                    .replace("[START_KRİTİK_YAPILAR]", "").replace("[/END_KRİTİK_YAPILAR]", "") \
                                    .replace("[START_HATALAR_VE_ONERILER]", "").replace("[/END_HATALAR_VE_ONERILER]", "")
                
                with open(rapor_yolu, "w", encoding="utf-8") as rf:
                    rf.write(temiz_cevap.strip())
                
                # CSV'ye satır ekleme
                with open(csv_yolu, "a", newline="", encoding="utf-8") as csv_file:
                    writer = csv.writer(csv_file)
                    writer.writerow([
                        dosya, dosya_yolu, dosya_amaci, ust_kat,
                        alt1, alt2, alt3,
                        dil_syntax, kritik_yapilar, hatalar_oneriler
                    ])
                    
                print(f"✅ Geliştirilmiş Şablona Uygun Rapor ve CSV Satırı Eklendi.")
                akilli_bekle(BEKLEME_SURESI)
                print("-" * 40)
                
            except Exception as e:
                print(f"❌ {dosya} işlenirken hata oluştu: {str(e)}")
                akilli_bekle(5.0)
                print("-" * 40)

print("✨ Tüm dosyalar başarıyla işlendi!")
