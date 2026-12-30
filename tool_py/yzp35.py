#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import time
import sys
import re
from pathlib import Path
from datetime import datetime
from typing import Literal, Tuple, List, Dict

if os.name == 'nt':
    import msvcrt

# ==================== 🎛️ YZA35 PROGRAMLAMA VE REFACTORING MODU AYARLARI ====================
AKTIF_PLATFORM: Literal["PROMPT_BRIDGE"] = "PROMPT_BRIDGE"

# ATILGAN Dosya ve Klasör Hiyerarşisi
TARANACAK_DIZIN = "C:/Users/mete/Downloads/BasicOyunSource/UXBc_Clean/UXBc/uxb/src"
CIKTI_KLASORU   = "C:/Users/mete/Desktop/Oyun_Envanter_Raporlari"
HEDEF_PLANI_YOLU = "C:/Users/mete/Desktop/Oyun_Envanter_Raporlari/ana_hedef_plan.txt"

# Bridge MVP Yapısı ve Transfer İzleme Dosyaları
BRIDGE_ROOT  = Path("C:/Users/mete/Downloads/BasicOyunSource/UXBc_Clean/UXBc/mete_prompt_bridge_mvp")
GONDER_DIZIN = BRIDGE_ROOT / "sample_folders" / "GONDER"
ALINAN_DIZIN = BRIDGE_ROOT / "sample_folders" / "ALINAN"
TAKIP_LOG_YOLU = BRIDGE_ROOT / "sample_folders" / "yza35_transfer_manifest.txt"

ENGELLE_KLASORLER = ['.git', '.venv', '__pycache__', 'build', 'dist', 'node_modules',
                     '.vscode', '.codex', 'venv', 'env', 'bin', 'obj',
                     'debug', 'release', '_retired' , '_work']

UZANTILAR: Tuple[str, ...] = ('.asm', '.c', '.cpp', '.bas', '.fbs')
# ========================================================================================

# Klasör Güvenceleri
GONDER_DIZIN.mkdir(parents=True, exist_ok=True)
ALINAN_DIZIN.mkdir(parents=True, exist_ok=True)

def kullanici_q_kontrol() -> None:
    if os.name == 'nt' and msvcrt.kbhit():
        tus = msvcrt.getch().decode('utf-8', errors='ignore').lower()
        if tus == 'q':
            print("\n🛑 Kullanıcı talebiyle yza35 Refactoring Motoru güvenli şekilde DURDURULDU!")
            sys.exit(0)

def ana_hedef_plani_yukle() -> str:
    if os.path.exists(HEDEF_PLANI_YOLU):
        try:
            return Path(HEDEF_PLANI_YOLU).read_text(encoding="utf-8")
        except Exception as e:
            print(f"⚠️ Ana hedef planı okunurken hata oluştu, varsayılan kullanılacak: {str(e)}")
    return "Kod yapısını optimize et, syntax hatalarını düzelt ve temiz kod standartlarına uyarla."

# --- 🚀 ADIM 1: PROJE AĞACININ ÇIKARTILMASI VE ENVANTER DETAYLANDIRILMASI ---
print("🚀 yza35 Kod Düzeltme ve Refactoring Fabrikası Başlatılıyor...")
hedef_plan_icerik = ana_hedef_plani_yukle()

proje_klasor_agaci: Dict[str, List[str]] = {}
toplam_proje_dosyalari = 0

for kok_dizin, klasorler, dosyalar in os.walk(TARANACAK_DIZIN):
    klasorler[:] = [k for k in klasorler if k not in ENGELLE_KLASORLER]
    if os.path.abspath(CIKTI_KLASORU) in os.path.abspath(kok_dizin):
        continue
    
    gecerli_dosyalar = [d for d in dosyalar if d.endswith(UZANTILAR) and d != "yapayzekaenvanter.py"]
    if gecerli_dosyalar:
        proje_klasor_agaci[kok_dizin] = gecerli_dosyalar
        toplam_proje_dosyalari += len(gecerli_dosyalar)

print(f"📊 Toplam Yapılandırılacak Klasör Sektörü: {len(proje_klasor_agaci)}")
print(f"📂 Toplam Taranacak Kaynak Dosya Sayısı: {toplam_proje_dosyalari}")
print(f"📝 Manifesto Log Çıktısı: {TAKIP_LOG_YOLU}\n" + "="*80)

# Manifesto Dosyasını Sıfırla ve Başlığı Yaz
with open(TAKIP_LOG_YOLU, "w", encoding="utf-8") as t_log:
    t_log.write(f"=== YZA35 TRANSFER VE YERLEŞİM MANİFESTO - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===\n")
    t_log.write(f"TOPLAM DOSYA SAYISI: {toplam_proje_dosyalari}\n\n")

# --- 🔄 ADIM 2: HİYERARŞİK SEKTÖR DÖNGÜSÜ ---
for ana_klasor, dosya_listesi in proje_klasor_agaci.items():
    kullanici_q_kontrol()
    
    klasordeki_toplam_dosya = len(dosya_listesi)
    print(f"\n📁 Sektör İşleniyor: {ana_klasor} (Bu Klasörde {klasordeki_toplam_dosya} Dosya Var)")
    
    with open(TAKIP_LOG_YOLU, "a", encoding="utf-8") as t_log:
        t_log.write(f"<{ana_klasor}>\n")

    # Her yeni klasör ağacında dosya sıra numarası 1'den başlar
    for dosya_sira_no, dosya in enumerate(dosya_listesi, start=1):
        kullanici_q_kontrol()
        
        dosya_yolu = os.path.join(ana_klasor, dosya)
        dosya_boyutu_kb = os.path.getsize(dosya_yolu) / 1024
        
        temiz_ad = dosya_yolu.replace(TARANACAK_DIZIN, "").replace("\\", "_").replace("/", "_").strip("_")
        rapor_adi = f"Rapor_{temiz_ad.replace('.', '_')}.txt"
        rapor_yolu = os.path.join(CIKTI_KLASORU, rapor_adi)
        
        if os.path.exists(rapor_yolu):
            print(f" └─>  Zaten Yeniden Yapılandırılmış (Atlanıyor): {dosya} [Sıra: {dosya_sira_no}]")
            with open(TAKIP_LOG_YOLU, "a", encoding="utf-8") as t_log:
                t_log.write(f"<basari durumu OK > , <klasordeki dosya sayisi {klasordeki_toplam_dosya}> , <dosya sira no {dosya_sira_no}>, <dosya adi {dosya}> [Önceden Tamamlanmış]\n")
            continue
            
        print(f" └─>  Okunuyor: {dosya} ({dosya_boyutu_kb:.2f} KB) [Sıra: {dosya_sira_no} / {klasordeki_toplam_dosya}]")
        
        try:
            kod_satirlari: List[str] = []
            with open(dosya_yolu, "r", encoding="utf-8", errors="ignore") as f:
                for i, satir in enumerate(f):
                    if i >= 4500:
                        kod_satirlari.append("\n... [DOSYA KESİLDİ] ...")
                        break
                    kod_satirlari.append(satir)
            
            kod_icerigi = "".join(kod_satirlari)

            # Sıfır gürültü, doğrudan kod ve yerleşim odaklı prompt tasarımı
            prompt = f"""
            # ANA HEDEF PLAN VE STRATEJİK KURALLAR:
            {hedef_plan_icerik}
            
            # GÖREV:
            Aşağıdaki kaynak kodu yukarıdaki ana hedef plana göre baştan aşağı incele, refactor et ve düzeltilmiş temiz haliyle yeniden oluştur.
            
            # KESİN KURALLAR:
            1. Yanıtında kod dışı hiçbir açıklama, giriş, selamlama veya sonuç cümlesi YAZMA.
            2. Markdown kod blokları (```) veya html etiketleri kesinlikle KULLANMA.
            3. Yanıt metni doğrudan derleyicinin çalıştırabileceği temiz ve ham kod içeriği olmalı.
            
            # HEDEF DOSYA ADI: {dosya}
            # DOSYA TAM YOLU: {dosya_yolu}
            
            # ORİJİNAL KOD İÇERİĞİ:
            {kod_icerigi}
            """

            zaman_damgasi = datetime.now().strftime("%Y%m%d_%H%M%S")
            gonderim_dosya_adi = f"{zaman_damgasi}_{dosya.replace('.', '_')}.txt"
            gonderim_yolu = GONDER_DIZIN / gonderim_dosya_adi
            
            gonderim_yolu.write_text(prompt, encoding="utf-8")
            
            beklenen_cevap_yolu = ALINAN_DIZIN / f"{zaman_damgasi}_{dosya.replace('.', '_')}.txt"
            beklenen_hata_yolu = ALINAN_DIZIN / f"{zaman_damgasi}_{dosya.replace('.', '_')}.error.txt"
            
            # Büyük kod yapıları için üst limit (Timeout) saniyesi
            bridge_timeout_saniye = 400  
            baslangic_zamani = time.time()
            basari_durumu = "NO"
            cevap = ""
            
            while True:
                kullanici_q_kontrol()
                if beklenen_cevap_yolu.exists():
                    ham_cevap_metni = beklenen_cevap_yolu.read_text(encoding="utf-8", errors="replace")
                    if "===== ANSWER =====" in ham_cevap_metni:
                        cevap = ham_cevap_metni.split("===== ANSWER =====")[1].strip()
                    else:
                        cevap = ham_cevap_metni.strip()
                    basari_durumu = "OK"
                    break
                    
                if beklenen_hata_yolu.exists():
                    basari_durumu = "NO"
                    break
                    
                if time.time() - baslangic_zamani > bridge_timeout_saniye:
                    basari_durumu = "NO"
                    break
                    
                time.sleep(1.0)
                
            # Gelen cevabın rapora yazılması (Başarılı ise)
            if basari_durumu == "OK" and cevap:
                with open(rapor_yolu, "w", encoding="utf-8") as rf:
                    rf.write(cevap.strip())
            
            # Yapısal Log kaydının Manifesto dosyasına eklenmesi
            with open(TAKIP_LOG_YOLU, "a", encoding="utf-8") as t_log:
                t_log.write(f"<basari durumu {basari_durumu} > , <klasordeki dosya sayisi {klasordeki_toplam_dosya}> , <dosya sira no {dosya_sira_no}>, <dosya adi {dosya}>\n")
                
            if basari_durumu == "OK":
                print(f"    ↳ ✅ İşlem Başarılı. Sıradaki dosyaya geçiliyor...")
            else:
                print(f"    ↳ ❌ İşlem Zaman Aşımına Uğradı veya Hata Aldı.")
            
        except Exception as e:
            print(f"    ↳ ❌ Beklenmeyen Kritik Hata: {str(e)}")
            with open(TAKIP_LOG_YOLU, "a", encoding="utf-8") as t_log:
                t_log.write(f"<basari durumu NO > , <klasordeki dosya sayisi {klasordeki_toplam_dosya}> , <dosya sira no {dosya_sira_no}>, <dosya adi {dosya}> [Hata: {str(e)}]\n")
            time.sleep(2.0)

# --- 📊 ADIM 3: İŞ BİTİMİ KAPSAMLI MUTABAKAT VE EKSİK AUDIT RAPORU ---
print("\n" + "="*80)
print("📊 [POST-PROCESS AUDIT] Tüm klasörler taranıyor ve eksik analizler ayıklanıyor...")

gonderilenler_listesi = os.listdir(GONDER_DIZIN)
alinanlar_listesi = os.listdir(ALINAN_DIZIN)

gonderilen_sayac = len([f for f in gonderilenler_listesi if f.endswith('.txt')])
alinan_sayac = len([f for f in alinanlar_listesi if f.endswith('.txt') and not f.endswith('.error.txt')])
hatali_sayac = len([f for f in alinanlar_listesi if f.endswith('.error.txt')])

print(f"📈 GENEL TRANSFER DURUMU -> TOPLAM GÖNDERİLEN: {gonderilen_sayac} | BAŞARILI CEVAP: {alinan_sayac} | ALINAN HATALI: {hatali_sayac}")
print("\n🕵️ Eksik, Hatalı veya Tekrar İstenmesi Gereken Dosyalar Listesi:")

hata_sayisi = 0
for k_dizin, _, d_listesi in os.walk(TARANACAK_DIZIN):
    for d in d_listesi:
        if d.endswith(UZANTILAR) and d != "yapayzekaenvanter.py":
            clean_mask = d.replace('.', '_')
            gonderilmis = any(clean_mask in gf for gf in gonderilenler_listesi)
            cevap_gelmis = any(clean_mask in af for af in alinanlar_listesi if not af.endswith('.error.txt'))
            hata_almis = any(clean_mask in ef for ef in alinanlar_listesi if ef.endswith('.error.txt'))
            
            if not gonderilmis:
                print(f"  ⚠️  [KAYNAKTA VAR - GÖNDERİLMEMİŞ]: {d} -> Klasör: {k_dizin}")
                hata_sayisi += 1
            elif gonderilmis and not cevap_gelmis and not hata_almis:
                print(f"  ⏳ [KAYNAKTA VAR - TIMEOUT/CEVAP YOK]: {d}")
                hata_sayisi += 1
            elif hata_almis:
                print(f"  ❌ [KAYNAKTA VAR - EKLENTİ HATA YAPTI]: {d} (.error.txt mevcut)")
                hata_sayisi += 1

if hata_sayisi == 0:
    print("  🎉 Harika! Tüm proje eksiksiz ve %100 başarıyla yapılandırıldı.")
else:
    print(f"  💡 Toplam {hata_sayisi} adet sorunlu dosya belirlendi. Bu listeye göre tekrar istek tetiklenebilir.")

print("\n✨ yza35 Akıllı Refactoring İşlemi Sona Erdi!")