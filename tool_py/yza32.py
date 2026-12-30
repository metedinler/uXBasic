import os
import time
import csv
import sys
import re
from pathlib import Path
from datetime import datetime
from typing import Literal, Tuple, List, Any, Union, cast

if os.name == 'nt':
    import msvcrt

# ==================== 🎛️ PLATFORM AYARI ====================
AKTIF_PLATFORM: Literal["PROMPT_BRIDGE"] = "PROMPT_BRIDGE"

TARANACAK_DIZIN = "C:/Users/mete/Downloads/BasicOyunSource/UXBc_Clean/UXBc/uxb/src"
CIKTI_KLASORU   = "C:/Users/mete/Desktop/Oyun_Envanter_Raporlari"

# Opera eklentinizin izleyeceği tam klasör yolları
BRIDGE_ROOT  = Path("C:/Users/mete/Downloads/BasicOyunSource/UXBc_Clean/UXBc/mete_prompt_bridge_mvp")
GONDER_DIZIN = BRIDGE_ROOT / "sample_folders" / "GONDER"
ALINAN_DIZIN = BRIDGE_ROOT / "sample_folders" / "ALINAN"

ENGELLE_KLASORLER = ['.git', '.venv', '__pycache__', 'build', 'dist', 'node_modules',
                     '.vscode', '.codex', 'venv', 'env', 'bin', 'obj',
                     'debug', 'release', '_retired' , '_work']
# =========================================================================

GONDER_DIZIN.mkdir(parents=True, exist_ok=True)
ALINAN_DIZIN.mkdir(parents=True, exist_ok=True)

UZANTILAR: Tuple[str, ...] = ('.asm', '.c', '.cpp', '.bas', '.fbs')

if not os.path.exists(CIKTI_KLASORU):
    os.makedirs(CIKTI_KLASORU)

csv_yolu: str = os.path.join(CIKTI_KLASORU, "proje_envanteri.csv")

if not os.path.exists(csv_yolu):
    with open(csv_yolu, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow([
            "Dosya Adi", "Yol", "Dosya Amaci", "Ust Kategori", 
            "Alt Kategori 1", "Alt Kategori 2", "Alt Kategori 3", 
            "Dil ve Syntax", "Kritik Yapilar", "Hatalar ve Oneriler"
        ])

def etiket_ici_al(metin: str, acis: str, kapanis: str) -> str:
    try:
        if acis in metin and kapanis in metin:
            return metin.split(acis)[1].split(kapanis)[0].strip()
        return "Ayıklanamadı"
    except:
        return "Ayıklanamadı"

def kategorileri_ayir(kategori_metni: str) -> Tuple[str, str, str, str]:
    ust_kat, alt1, alt2, alt3 = "Belirtilmedi", "Belirtilmedi", "Belirtilmedi", "Belirtilmedi"
    if not kategori_metni or kategori_metni == "Ayıklanamadı":
        return ust_kat, alt1, alt2, alt3
    try:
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

def akilli_bekle(saniye_sure: float) -> None:
    print(f"⏱_ Bekleniyor... {saniye_sure} saniye. (Durdurmak için 'q' tuşuna basın)")
    for _ in range(int(saniye_sure * 2)):
        time.sleep(0.5)
        if os.name == 'nt' and msvcrt.kbhit():
            tus = msvcrt.getch().decode('utf-8', errors='ignore').lower()
            if tus == 'q':
                print("\n🛑 Kullanıcı talebiyle program güvenli şekilde DURDURULDU!")
                sys.exit(0)

print(f"🚀 [MEVCUT MOD: {AKTIF_PLATFORM}] - Derin Analiz Başlıyor...\n💾 Tablo Çıktısı: {csv_yolu}\n" + "="*60)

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
                print(f"⏭_ Zaten Analiz Edilmiş (Atlanıyor): {dosya}")
                continue
                
            # --- EKLEME BAŞLANGICI: BOYUT VE SAYAÇ GÖSTERİMİ ---
            dosya_boyutu_kb = os.path.getsize(dosya_yolu) / 1024
            print(f"🔍 Okunuyor ve Derin Analiz Ediliyor: {dosya} [Boyut: {dosya_boyutu_kb:.2f} KB]")
            # --- EKLEME BITIŞI ---
            
            try:
                kod_satirlari: List[str] = []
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
                - Eğer sözdizimi (syntax), mantık, veri tipi uyumsuzluğu veya tanımsız değişken gibi bir hata varsa; satır numarasını ve hatayı yaz. ALTINA KES KESİNLİKLE "Öneri:" başlığıyla bu hatanın nasıl tamir edilmesi gerektiğini adım adım açıkla.
                - Eğer performans, bellek veya mimari bir risk varsa; riski açıkla ve "Öneri:" başlığıyla nasıl optimize edilmesi gerektiğini belirt.
                - Hata ve risk hiç yoksa tam olarak "Hata bulunamadı." yaz.
                [/END_HATALAR_VE_ONERILER]
                
                Dosya İçeriği (İlk 4500 Satıra Kadar):
                {kod_icerigi}
                """

                cevap: str = ""

                # Zaman damgası üret ve GONDER klasörüne dosyayı bırak
                zaman_damgasi = datetime.now().strftime("%Y%m%d_%H%M%S")
                gonderim_dosya_adi = f"{zaman_damgasi}_{dosya.replace('.', '_')}.txt"
                gonderim_yolu = GONDER_DIZIN / gonderim_dosya_adi
                
                gonderim_yolu.write_text(prompt, encoding="utf-8")
                print(f"📥 Bot için prompt diske yazıldı: {gonderim_dosya_adi}")
                print("⏳ Opera eklentisinden cevap bekleniyor (ALINAN klasörü izleniyor)...")
                
                # ALINAN klasöründe dosyanın düşmesini bekle (Polling)
                beklenen_cevap_yolu = ALINAN_DIZIN / f"{zaman_damgasi}_{dosya.replace('.', '_')}.txt"
                beklenen_hata_yolu = ALINAN_DIZIN / f"{zaman_damgasi}_{dosya.replace('.', '_')}.error.txt"
                
                bridge_timeout_saniye = 720  # 12 dakika  
                baslangic_zamani = time.time()
                
                while True:
                    if beklenen_cevap_yolu.exists():
                        ham_cevap_metni = beklenen_cevap_yolu.read_text(encoding="utf-8", errors="replace")
                        if "===== ANSWER =====" in ham_cevap_metni:
                            cevap = ham_cevap_metni.split("===== ANSWER =====")[1].strip()
                        else:
                            cevap = ham_cevap_metni.strip()
                        break
                        
                    if beklenen_hata_yolu.exists():
                        hata_metni = beklenen_hata_yolu.read_text(encoding="utf-8", errors="replace")
                        raise RuntimeError(f"Eklenti Hatası: {hata_metni}")
                        
                    if time.time() - baslangic_zamani > bridge_timeout_saniye:
                        raise TimeoutError("Opera eklentisinden yanıt gelme süresi doldu.")
                        
                    time.sleep(1.0)  

                # Veri ayıklama ve CSV kayıt
                dosya_amaci = etiket_ici_al(cevap, "[START_DOSYA_AMACI]", "[/END_DOSYA_AMACI]")
                kategori_ham = etiket_ici_al(cevap, "[START_OTOMATİK_KATEGORİ]", "[/END_OTOMATİK_KATEGORİ]")
                dil_syntax = etiket_ici_al(cevap, "[START_DIL_VE_SYNTAX]", "[/END_DIL_VE_SYNTAX]")
                kritik_yapilar = etiket_ici_al(cevap, "[START_KRİTİK_YAPILAR]", "[/END_KRİTİK_YAPILAR]")
                hatalar_oneriler = etiket_ici_al(cevap, "[START_HATALAR_VE_ONERILER]", "[/END_HATALAR_VE_ONERILER]")
                
                ust_kat, alt1, alt2, alt3 = kategorileri_ayir(kategori_ham)
                
                cevap_str = cast(str, cevap)
                temiz_cevap = cevap_str.replace("[START_DOSYA_AMACI]", "").replace("[/END_DOSYA_AMACI]", "") \
                                        .replace("[START_OTOMATİK_KATEGORİ]", "").replace("[/END_OTOMATİK_KATEGORİ]", "") \
                                        .replace("[START_DIL_VE_SYNTAX]", "").replace("[/END_DIL_VE_SYNTAX]", "") \
                                        .replace("[START_KRİTİK_YAPILAR]", "").replace("[/END_KRİTİK_YAPILAR]", "") \
                                        .replace("[START_HATALAR_VE_ONERILER]", "").replace("[/END_HATALAR_VE_ONERILER]", "")
                
                with open(rapor_yolu, "w", encoding="utf-8") as rf:
                    rf.write(temiz_cevap.strip())
                
                with open(csv_yolu, "a", newline="", encoding="utf-8") as csv_file:
                    writer = csv.writer(csv_file)
                    writer.writerow([
                        dosya, dosya_yolu, dosya_amaci, ust_kat,
                        alt1, alt2, alt3,
                        dil_syntax, kritik_yapilar, hatalar_oneriler
                    ])
                    
                print(f"✅ Rapor ve CSV Başarıyla Güncellendi.")
                akilli_bekle(5.0)
                print("-" * 40)
                
            except KeyboardInterrupt:
                print("\n🛑 Program durduruldu.")
                sys.exit(0)
            except Exception as e:
                print(f"❌ {dosya} işlenirken hata oluştu: {str(e)}")
                akilli_bekle(5.0)
                print("-" * 40)

print("✨ Tüm envanter Tarama ve Gonderme Alma işlemi tamamlandı!")
# --- EKLEME BAŞLANGICI: İŞ BİTİMİ DETAYLI TARAMA VE AUDIT RAPORU ---
print("\n📊 [POST-PROCESS] Klasörler taranıyor ve mutabakat raporu çıkarılıyor...")

gonderilenler = os.listdir(GONDER_DIZIN)
alinanlar = os.listdir(ALINAN_DIZIN)

gonderilen_sayac = len([f for f in gonderilenler if f.endswith('.txt')])
alinan_sayac = len([f for f in alinanlar if f.endswith('.txt') and not f.endswith('.error.txt')])
hatali_sayac = len([f for f in alinanlar if f.endswith('.error.txt')])

print(f"📈 Özet: GÖNDERİLEN Ögeler: {gonderim_dosya_adi if 'gonderim_dosya_adi' in locals() else gonderilen_sayac} adet | ALINANLAR: {alinan_sayac} adet | HATALILAR: {hatali_sayac} adet")

print("\n🕵️ Eksik ve Hatalı Analiz Kontrol Listesi:")
for k_dizin, _, d_listesi in os.walk(TARANACAK_DIZIN):
    for d in d_listesi:
        if d.endswith(UZANTILAR) and d != "yapayzekaenvanter.py":
            # Dosya bazlı eşleştirme maskesi
            clean_mask = d.replace('.', '_')
            gonderilmis = any(clean_mask in gf for gf in gonderilenler)
            cevap_gelmis = any(clean_mask in af for af in alinanlar if not af.endswith('.error.txt'))
            hata_almis = any(clean_mask in ef for ef in alinanlar if ef.endswith('.error.txt'))
            
            if not gonderilmis:
                print(f"⚠️  [KAYNAKTA VAR - GÖNDERİLMEMİŞ]: {d} -> Yolu: {k_dizin}")
            elif gonderilmis and not cevap_gelmis and not hata_almis:
                print(f"⏳ [KAYNAKTA VAR - CEVAP GELMEDİ (TIMEOUT)]: {d}")
            elif hata_almis:
                print(f"❌ [KAYNAKTA VAR - HATA DOSYASI OLUŞMUŞ]: {d} (.error.txt mevcut, tekrar istenecek)")

print("✨ Tüm envanter tarama işlemi tamamlandı!")
print("✨ ! HAYIRLI OLSUN !")
# --- EKLEME BİTİŞİ ---

