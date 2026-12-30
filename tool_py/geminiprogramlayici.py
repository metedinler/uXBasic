import os
from pathlib import Path
import zipfile
import io
import base64
from google import genai
from google.genai import types

# ==================== KULLANICI AYARLARI ====================
PROJE_KLASORU = os.environ.get("UXB_PROJECT_ROOT", str(Path(__file__).resolve().parents[1] / "src"))
YAMA_VE_EMIRLER_DOSYASI = os.environ.get("UXB_COMMAND_FILE", str(Path(__file__).resolve().parents[2] / "emirler.txt"))
CIKTI_ZIP_YOLU = os.environ.get("UXB_OUTPUT_ZIP", str(Path(__file__).resolve().parents[1] / "build" / "Guncellenmis_Proje.zip"))
# ============================================================

API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
if not API_KEY:
    raise SystemExit("GEMINI_API_KEY ortam degiskeni ayarlanmadi; anahtari kaynak koda yazmayin.")

client = genai.Client(api_key=API_KEY)

def projeyi_zipler(kaynak_klasor):
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for kok_dizin, klasorler, dosyalar in os.walk(kaynak_klasor):
            for dosya in dosyalar:
                tam_yol = os.path.join(kok_dizin, dosya)
                if "proje_mühendisi.py" in dosya or ".zip" in dosya:
                    continue
                göreceli_yol = os.path.relpath(tam_yol, kaynak_klasor)
                zip_file.write(tam_yol, göreceli_yol)
    return zip_buffer.getvalue()

print("📦 1. Adım: Proje dosyaları ve kaynak kodlar zipleşiyor...")
proje_zip_verisi = projeyi_zipler(PROJE_KLASORU)

print("📝 2. Adım: Emirler ve yamalar okunuyor...")
with open(YAMA_VE_EMIRLER_DOSYASI, "r", encoding="utf-8", errors="ignore") as f:
    emirler_metni = f.read()

# Gemini'a zip dosyasını güvenle göndermek için byte formatına alıyoruz
zip_part = types.Part.from_bytes(
    data=proje_zip_verisi,
    mime_type='application/zip',
)

prompt = f"""
Sana bütün halinde bir yazılım projesi zip dosyası ve bu proje üzerinde yapmanı istediğim emirler/yamalar veriyorum.

Benim Emirlerim ve Yamalarım:
{emirler_metni}

Görevlerin:
1. Sana verdiğim emirleri satır satır uygula.
2. Belirttiğim kod dosyalarını incele ve yamalardaki yeni kodlarla kusursuz şekilde birleştir.
3. Değişken adı kopmalarını, syntax hatalarını ve mantık hatalarını birleştirme esnasında otomatik düzelt.
4. İşlem bittiğinde, güncellenmiş TÜM proje klasör yapısını ve dosyalarını YENİDEN BİR ZIP DOSYASI HALİNE GETİR.
5. Bana çıktı olarak YALNIZCA bu yeni zip dosyasının Base64 kodunu döndür. Yanıtında başka hiçbir açıklama metni veya markdown olmasın, sadece saf Base64 string olsun.
"""

print("🧠 3. Adım: Proje buluta yükleniyor ve Gemini projeyi inşa ediyor (Bu işlem 30-40 saniye sürebilir)...")
# Bu büyük ve bütünsel işlem için en gelişmiş model olan Gemini 2.5 Pro kullanıyoruz
response = client.models.generate_content(
    model='gemini-2.5-pro',
    contents=[zip_part, prompt]
)

print("💾 4. Adım: Güncellenmiş proje buluttan geri alınıyor...")
try:
    # Gelen yanıtı temizleyip tekrar zip dosyasına dönüştürüyoruz
    temiz_b64 = response.text.strip().replace("```", "").replace("zip", "").strip()
    guncel_zip_verisi = base64.b64decode(temiz_b64)
    
    with open(CIKTI_ZIP_YOLU, "wb") as f:
        f.write(guncel_zip_verisi)
    print(f"\n✨ BAŞARILI! Yapay zeka tüm yamaları uyguladı ve projeyi birleştirdi.")
    print(f"📁 Güncellenmiş projeniz hazır: {CIKTI_ZIP_YOLU}")
except Exception as e:
    print(f"\n❌ Dosya geri alınırken hata oluştu (B64 Dönüşüm Hatası): {str(e)}")
    print("Gemini'ın verdiği ham yanıtı kontrol edin.")
