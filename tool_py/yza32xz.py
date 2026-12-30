import os
from pathlib import Path
import time
import csv
import sys
import re
from typing import Literal, Tuple, List, Any, Union, cast
import openai  # OpenAI spesifik hata yakalama için eklendi
from google import genai
from openai import OpenAI

if os.name == 'nt':
    import msvcrt

# ==================== 🎛️ PLATFORM VE ANAHTAR AYARLARI ====================
# Pylance'ın Literal kilitlenmesini engellemek için tipi açıkça tanımlıyoruz:
AKTIF_PLATFORM: Literal["GEMINI", "GROQ", "OPENROUTER"] = "OPENROUTER"

GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GROQ_KEY = os.environ.get("GROQ_API_KEY", "").strip()
OPENROUTER_KEY = os.environ.get("OPENROUTER_API_KEY", "").strip()
_required_keys = {"GEMINI": GEMINI_KEY, "GROQ": GROQ_KEY, "OPENROUTER": OPENROUTER_KEY}
if not _required_keys.get(AKTIF_PLATFORM, ""):
    raise SystemExit(f"{AKTIF_PLATFORM} API anahtari ortam degiskeninde ayarlanmadi; anahtari kaynak koda yazmayin.")

# ==================== 🎛️ PLATFORM VE ANAHTAR AYARLARI ====================
# AKTIF_PLATFORM = "OPENROUTER"  # "GEMINI", "GROQ" veya "OPENROUTER"

# 🔑 API anahtarlarınız (Boş kalmaması için "" eklendi)

TARANACAK_DIZIN = os.environ.get("UXB_INVENTORY_ROOT", str(Path(__file__).resolve().parents[1] / "src"))
CIKTI_KLASORU = os.environ.get("UXB_INVENTORY_OUTPUT", str(Path(__file__).resolve().parents[1] / "reports" / "ai_inventory"))
ENGELLE_KLASORLER = ['.git', '.venv', '__pycache__', 'build', 'dist', 'node_modules',
                        '.vscode', '.codex', 'venv', 'env', 'bin', 'obj',
                        'debug', 'release', '_retired' , '_work']
# =========================================================================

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

# 🤖 İstemci Fabrikası: İhtiyaca göre istemcileri dinamik üretir
def istemci_hazirla(platform: str) -> Tuple[Any, str, float]:
    if platform == "GEMINI":
        return genai.Client(api_key=GEMINI_KEY, http_options={'api_version': 'v1'}), "gemini-2.5-flash", 13.0
    elif platform == "GROQ":
        return OpenAI(base_url="https://api.groq.com/openai/v1", api_key=GROQ_KEY), "llama-3.1-70b-versatile", 4.0
    else:  # OPENROUTER
        return OpenAI(
            base_url="https://openrouter.ai/api/v1", 
            api_key=OPENROUTER_KEY,
            default_headers={"HTTP-Referer": "https://localhost", "X-Title": "uxbasiC Compiler Analyzer"}
        ), "qwen/qwen3-coder:free", 4.0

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
    print(f"⏱️ Kota koruması için {saniye_sure} saniye bekleniyor... (Durdurmak için 'q' tuşuna basın)")
    for _ in range(int(saniye_sure * 2)):
        time.sleep(0.5)
        if os.name == 'nt' and msvcrt.kbhit():
            tus = msvcrt.getch().decode('utf-8', errors='ignore').lower()
            if tus == 'q':
                print("\n🛑 Kullanıcı talebiyle program güvenli şekilde DURDURULDU!")
                sys.exit(0)

# Ana döngü öncesi varsayılan istemciyi kur
aktif_platform_su_an = AKTIF_PLATFORM
client, model_adi, bekleme_suresi = istemci_hazirla(aktif_platform_su_an)

print(f"🚀 [BAŞLANGIÇ PLATFORMU: {aktif_platform_su_an}] - Derin Analiz Başlıyor...\n💾 Tablo Çıktısı: {csv_yolu}\n" + "="*60)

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
                
            print(f"🔍 Okunuyor ve Derin Analiz Ediliyor: {dosya} (Mevcut Model: {model_adi})")
            
            try:
                kod_satirlari: List[str] = []
                with open(dosya_yolu, "r", encoding="utf-8", errors="ignore") as f:
                    for i, satir in enumerate(f):
                        if i >= 4500:
                            kod_satirlari.append("\n... [DOSYA KESİLDİ] ...")
                            break
                        kod_satirlari.append(satir)
                
                kod_icerigi = "".join(kod_satirlari)

                prompt = f"Dosya Adı: {dosya}\n\n[İçerik analizi prompt şablonu buraya gelecek]...\n{kod_icerigi}" # Prompt şablonunuz aynen korunacak

                cevap: str = ""
                deneme_sayisi = 0
                maks_deneme = 2 # Hata durumunda 2. bir platforma düşmek için limit

                while deneme_sayisi < maks_deneme:
                    try:
                        if aktif_platform_su_an == "GEMINI" and isinstance(client, genai.Client):
                            response = client.models.generate_content(model=model_adi, contents=prompt)
                            cevap = response.text if response.text else ""
                        elif isinstance(client, OpenAI):
                            # Maksimum dahili bekleme süresini sınırlamak için timeout ekliyoruz
                            response = client.chat.completions.create(
                                model=model_adi,
                                messages=[{"role": "user", "content": prompt}],
                                timeout=30.0
                            )
                            if hasattr(response, 'choices') and len(response.choices) > 0:
                                content = response.choices[0].message.content
                                cevap = content if content else ""
                        
                        if cevap: # Başarılı yanıt alındıysa döngüden çık
                            break

                    except (openai.RateLimitError, openai.APIStatusError) as api_err:
                        deneme_sayisi += 1
                        if deneme_sayisi < maks_deneme:
                            # OpenRouter tıkandıysa otomatik olarak GEMINI'ye geçiş yap (Yedek Hat / Fallback)
                            yeni_hedef: Literal["GEMINI", "GROQ", "OPENROUTER"] = "GEMINI" if aktif_platform_su_an == "OPENROUTER" else "OPENROUTER"
                            print(f"⚠️ {aktif_platform_su_an} Kotası Doldu (429). Otomatik olarak {yeni_hedef} platformuna geçiş yapılıyor...")
                            aktif_platform_su_an = yeni_hedef
                            client, model_adi, bekleme_suresi = istemci_hazirla(aktif_platform_su_an)
                        else:
                            raise api_err # İki hat da tıkandıysa ana hata bloğuna fırlat
                
                # Etiket ayıklama ve rapor kaydetme işlemleri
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
                    
                print(f"✅ Rapor ve CSV Başarıyla Eklendi.")
                akilli_bekle(bekleme_suresi)
                print("-" * 40)
                
            except KeyboardInterrupt:
                print("\n🛑 Kullanıcı terminalden kesme sinyali gönderdi (Ctrl+C). Program kapatılıyor...")
                sys.exit(0)
            except Exception as e:
                print(f"❌ {dosya} işlenirken beklenmeyen hata oluştu: {str(e)}")
                akilli_bekle(5.0)
                print("-" * 40)

print("✨ Tüm envanter tarama işlemi tamamlandı!")
