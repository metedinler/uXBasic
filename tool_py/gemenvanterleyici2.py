import os
from pathlib import Path
import time
import csv
import sys
import re
from google import genai

if os.name == 'nt':
    import msvcrt

# ==================== KULLANICI AYARLARI ====================
# openrouter api keyim.
# gemini-1.5-flash modeli günlük 1500 istek hakkı verir ve asla kilitlenmez, bu yüzden onu kullanıyoruz
#groq modeli 
TARANACAK_DIZIN = os.environ.get("UXB_INVENTORY_ROOT", str(Path(__file__).resolve().parents[1] / "src"))
CIKTI_KLASORU = os.environ.get("UXB_INVENTORY_OUTPUT", str(Path(__file__).resolve().parents[1] / "reports" / "ai_inventory"))

ENGELLE_KLASORLER = ['.git', '.venv', '__pycache__', 'build', 'dist', 'node_modules', 
                     '.vscode', '.codex', 'venv', 'env', 'bin', 'obj', 'debug', 
                     'release', '_retired', '_work']
# ============================================================

# Eski kilitlenen satır yerine bunu yazın:
API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
if not API_KEY:
    raise SystemExit("GEMINI_API_KEY ortam degiskeni ayarlanmadi; anahtari kaynak koda yazmayin.")

client = genai.Client(api_key=API_KEY, http_options={'api_version': 'v1'})

#client = genai.Client(api_key=API_KEY)
UZANTILAR = ('.asm', '.c', '.cpp', '.fbs', '.py', '.bas')

if not os.path.exists(CIKTI_KLASORU):
    os.makedirs(CIKTI_KLASORU)

csv_yolu = os.path.join(CIKTI_KLASORU, "proje_envanteri_gelismis.csv")

# GELİŞMİŞ CSV BAŞLIKLARI: Kategoriler ve Dil Syntax'ı ayrı sütunlara bölündü
csv_basliklari = [
    "Dosya Adi", "Yol", "Dosya Amaci", "Ust Kategori", 
    "Alt Kategori 1", "Alt Kategori 2", "Alt Kategori 3", 
    "Dil_ve_Syntax_Ozellikleri", "Kritik Yapilar", "Hatalar ve Oneriler"
]

if not os.path.exists(csv_yolu):
    with open(csv_yolu, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(csv_basliklari)

def akilli_bekle(saniye_sure):
    print(f"⏱️ Kota koruması için {saniye_sure} saniye bekleniyor... (Durdurmak için 'q' tuşuna basın)")
    for _ in range(int(saniye_sure)):
        
        time.sleep(1)
        if os.name == 'nt' and msvcrt.kbhit():
            tus = msvcrt.getch().decode('utf-8', errors='ignore').lower()
            if tus == 'q':
                print("\n🛑 Kullanıcı talebiyle program güvenli şekilde DURDURULDU!")
                sys.exit(0)

def etiket_ici_al(metin, acis, kapanis):
    try:
        return metin.split(acis)[1].split(kapanis)[0].strip()
    except:
        return ""

def kategorileri_ayir(kategori_metni):
    # Varsayılan boş değerler
    ust = ""
    alt_katlar = ["", "", ""] 
    
    if not kategori_metni:
        return ust, alt_katlar[0], alt_katlar[1], alt_katlar[2]

    # Üst kategoriyi bul
    ust_eslesme = re.search(r'\*\*Üst Kategori:\*\*\s*(.*)', kategori_metni)
    if ust_eslesme:
        ust = ust_eslesme.group(1).strip()
        
    # Alt kategorileri bul ve | ile ayır
    alt_eslesme = re.search(r'\*\*Alt Kategori:\*\*\s*(.*)', kategori_metni)
    if alt_eslesme:
        alt_str = alt_eslesme.group(1).strip()
        alt_parcalar = [parca.strip() for parca in alt_str.split('|')]
        for i in range(min(len(alt_parcalar), 3)):
            alt_katlar[i] = alt_parcalar[i]
            
    return ust, alt_katlar[0], alt_katlar[1], alt_katlar[2]


print(f"🚀 Gelişmiş Derin Analiz Başlıyor...\n💾 Tablo Çıktısı: {csv_yolu}\n" + "="*60)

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
            
            # PROGRAM A'DEN GELEN AKILLI SKIP MEKANİZMASI
            if os.path.exists(rapor_yolu):
                print(f"⏭️  Zaten Analiz Edilmiş (Atlanıyor): {dosya}")
                continue
                
            print(f"🔍 Okunuyor ve Derin Analiz Ediliyor: {dosya}")
            
            try:
                kod_satirlari = []
                with open(dosya_yolu, "r", encoding="utf-8", errors="ignore") as f:
                    for i, satir in enumerate(f):
                        if i >= 4000:
                            kod_satirlari.append("\n... [DOSYA KESİLDİ] ...")
                            break
                        kod_satirlari.append(satir)
                
                kod_icerigi = "".join(kod_satirlari)
                
                # GELİŞTİRİLMİŞ PROMPT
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
                *   **Üst Kategori:** [Üst Başlık]
                *   **Alt Kategori:** [Alt Başlık 1] | [Alt Başlık 2] | [Alt Başlık 3]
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
                
                Dosya İçeriği (İlk 4000'a Satıra Kadar):
                {kod_icerigi}
                """
                
                response = client.models.generate_content(
                    model='gemini-1.5-flash', # Günlük 1500 istek hakkı verir ve asla kilitlenmez
                    contents=prompt,
                )


                cevap = response.text
                
                # ETİKET AYIKLAMA İŞLEMLERİ
                dosya_amaci = etiket_ici_al(cevap, "[START_DOSYA_AMACI]", "[/END_DOSYA_AMACI]") or "Ayıklanamadı"
                kategori_ham = etiket_ici_al(cevap, "[START_OTOMATİK_KATEGORİ]", "[/END_OTOMATİK_KATEGORİ]")
                dil_syntax = etiket_ici_al(cevap, "[START_DIL_VE_SYNTAX]", "[/END_DIL_VE_SYNTAX]") or "Ayıklanamadı"
                kritik_yapilar = etiket_ici_al(cevap, "[START_KRİTİK_YAPILAR]", "[/END_KRİTİK_YAPILAR]") or "Ayıklanamadı"
                hatalar_oneriler = etiket_ici_al(cevap, "[START_HATALAR_VE_ONERILER]", "[/END_HATALAR_VE_ONERILER]") or "Ayıklanamadı"
                
                # KATEGORİ PARÇALAMA FONKSİYONU ÇAĞRILMASI
                ust_kat, alt1, alt2, alt3 = kategorileri_ayir(kategori_ham)
                
                # İNSAN OKUNABİLİR ŞIK RAPOR (TXT Dosyası için etiketler temizleniyor)
                temiz_cevap = cevap.replace("[START_DOSYA_AMACI]", "").replace("[/END_DOSYA_AMACI]", "")\
                                  .replace("[START_OTOMATİK_KATEGORİ]", "").replace("[/END_OTOMATİK_KATEGORİ]", "")\
                                  .replace("[START_DIL_VE_SYNTAX]", "").replace("[/END_DIL_VE_SYNTAX]", "")\
                                  .replace("[START_KRİTİK_YAPILAR]", "").replace("[/END_KRİTİK_YAPILAR]", "")\
                                  .replace("[START_HATALAR_VE_ONERILER]", "").replace("[/END_HATALAR_VE_ONERILER]", "")
                
                with open(rapor_yolu, "w", encoding="utf-8") as rf:
                    rf.write(temiz_cevap)
                
                # CSV DOSYASINA YENİ SÜTUNLARLA YAZMA
                with open(csv_yolu, "a", newline="", encoding="utf-8") as csv_file:
                    writer = csv.writer(csv_file)
                    writer.writerow([
                        dosya, dosya_yolu, dosya_amaci, ust_kat, 
                        alt1, alt2, alt3, 
                        dil_syntax, kritik_yapilar, hatalar_oneriler
                    ])
                    
                print(f"✅ Şablona Uygun Rapor ve CSV Satırı Eklendi.")
                akilli_bekle(4.0)
                print("-" * 40)
                
            except Exception as e:
                print(f"❌ {dosya} işlenirken hata oluştu: {str(e)}")
                # 🛑 HATA DURUMUNDA DA DURDURABİLMEK İÇİN BURADA DA BEKLETİYORUZ
                akilli_bekle(5.0)
                print("-" * 40)

print("✨ Gelişmiş envanter işlemi tamamlandı! CSV dosyasını açıp filtreleyerek tüm hataları, önerileri ve dil sözdizimlerini inceleyebilirsiniz.")
