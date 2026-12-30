import os
from pathlib import Path
import time
import csv
import sys
from google import genai

if os.name == 'nt':
    import msvcrt

# ==================== KULLANICI AYARLARI ====================
TARANACAK_DIZIN = os.environ.get("UXB_INVENTORY_ROOT", str(Path(__file__).resolve().parents[1] / "src"))
CIKTI_KLASORU = os.environ.get("UXB_INVENTORY_OUTPUT", str(Path(__file__).resolve().parents[1] / "reports" / "ai_inventory"))
ENGELLE_KLASORLER = ['.git', '.venv', '__pycache__', 'build', 'dist', 'node_modules', '.vscode', '.codex', 'venv', 'env', 'bin', 'obj', 'debug', 'release', '_retired' , '_work']
# ============================================================

API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
if not API_KEY:
    raise SystemExit("GEMINI_API_KEY ortam degiskeni ayarlanmadi; anahtari kaynak koda yazmayin.")

client = genai.Client(api_key=API_KEY)
UZANTILAR = ('.asm', '.c', '.cpp', '.fbs', '.py', '.bas')

if not os.path.exists(CIKTI_KLASORU):
    os.makedirs(CIKTI_KLASORU)

csv_yolu = os.path.join(CIKTI_KLASORU, "proje_envanteri.csv")

if not os.path.exists(csv_yolu):
    with open(csv_yolu, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        # c maddesi uyarınca CSV sütun yapısı kuruldu
        writer.writerow(["Dosya Adi", "Yol", "Dosya Amaci", "Kategori", "Kritik Yapilar", "Hatalar ve Riskler"])

def akilli_bekle(saniye_sure):
    print(f"⏱️ Kota koruması için {saniye_sure} saniye bekleniyor... (Durdurmak için 'q' tuşuna basın)")
    for _ in range(int(saniye_sure)):
        time.sleep(1)
        if os.name == 'nt' and msvcrt.kbhit():
            tus = msvcrt.getch().decode('utf-8', errors='ignore').lower()
            if tus == 'q':
                print("\n🛑 Kullanıcı talebiyle program güvenli şekilde DURDURULDU!")
                sys.exit(0)

print(f"🚀 Şablona Uygun Derin Analiz Başlıyor...\n💾 Tablo Çıktısı: {csv_yolu}\n" + "="*60)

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
                
            print(f"🔍 Şablona Göre Analiz Ediliyor: {dosya}")
            
            try:
                kod_satirlari = []
                with open(dosya_yolu, "r", encoding="utf-8", errors="ignore") as f:
                    for i, satir in enumerate(f):
                        if i >= 2500:
                            kod_satirlari.append("\n... [DOSYA KESİLDİ] ...")
                            break
                        kod_satirlari.append(satir)
                
                kod_icerigi = "".join(kod_satirlari)
                
                # d ve e maddeleri uyarınca prompt ve cevap şablonu katı kurallara bağlandı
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
                
                Dosya İçeriği (İlk 2500 Satır):
                {kod_icerigi}
                """
                
                
                response = client.models.generate_content(
                    model='gemini-3.1-flash-lite', # Yeni nesil yüksek kotalı model
                    contents=prompt,
                )

                
                # response = client.models.generate_content(
                #     model='gemini-2.5-flash-lite', 
                #     contents=prompt,
                # )
                
                cevap = response.text
                
                # Katı etiket ayrıştırma (CSV parse güvenliği için)
                def etiket_ici_al(metin, acis, kapanis, varsayilan_baslik):
                    try:
                        icerik = metin.split(acis)[1].split(kapanis)[0].strip()
                        # Yapay zekanın CSV içine gizli koyduğu teknik etiket satırını temizliyoruz
                        return icerik.replace(varsayilan_baslik, "").strip()
                    except:
                        return "Ayıklanamadı"

                dosya_amaci = etiket_ici_al(cevap, "[START_DOSYA_AMACI]", "[/END_DOSYA_AMACI]", "### 1. DOSYA AMACI:")
                kategori = etiket_ici_al(cevap, "[START_OTOMATİK_KATEGORİ]", "[/END_OTOMATİK_KATEGORİ]", "### 2. OTOMATİK KATEGORİ:")
                kritik_yapilar = etiket_ici_al(cevap, "[START_KRİTİK_YAPILAR]", "[/END_KRİTİK_YAPILAR]", "### 3. KRİTİK YAPILAR:")
                hatalar = etiket_ici_al(cevap, "[START_HATALAR_VE_RISKLER]", "[/END_HATALAR_VE_RISKLER]", "### 4. HATALAR VE RISKLER:")
                
                # Temiz metin raporu kaydetme (Kullanıcıya gösterilecek olan şık çıktı)
                temiz_cevap = cevap.replace("[START_DOSYA_AMACI]", "").replace("[/END_DOSYA_AMACI]", "")\
                                  .replace("[START_OTOMATİK_KATEGORİ]", "").replace("[/END_OTOMATİK_KATEGORİ]", "")\
                                  .replace("[START_KRİTİK_YAPILAR]", "").replace("[/END_KRİTİK_YAPILAR]", "")\
                                  .replace("[START_HATALAR_VE_RISKLER]", "").replace("[/END_HATALAR_VE_RISKLER]", "")
                
                with open(rapor_yolu, "w", encoding="utf-8") as rf:
                    rf.write(temiz_cevap)
                
                # CSV dosyasına parse edilmiş temiz satır ekleniyor (c maddesi)
                with open(csv_yolu, "a", newline="", encoding="utf-8") as csv_file:
                    writer = csv.writer(csv_file)
                    writer.writerow([dosya, dosya_yolu, dosya_amaci, kategori, kritik_yapilar, hatalar])
                    
                print(f"✅ Şablona Uygun Rapor ve CSV Satırı Başarıyla Eklendi.")
                akilli_bekle(13.0)
                print("-" * 40)
                
            except Exception as e:
                print(f"❌ {dosya} işlenirken hata oluştu: {str(e)}\n")

print("✨ Şablonlu envanter işlemi tamamlandı! Çıktı klasöründeki metinleri ve CSV tablosunu inceleyebilirsiniz.")
