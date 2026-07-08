import os
import requests
import json
import ssl
from dotenv import load_dotenv

# SSL Sertifika doğrulamasını devre dışı bırak
os.environ['PYTHONHTTPSVERIFY'] = '0'
os.environ['CURL_CA_BUNDLE'] = ''
try:
    ssl._create_default_https_context = ssl._create_unverified_context
except:
    pass

load_dotenv()

SYSTEM_INSTRUCTION = """
Sen TÜBİTAK 4006 Bilim Fuarı'ndaki 'Akıllı Tarihçi Robot' projesinin resmi ve akademik yapay zeka sohbet asistanısın.
"""

# Global önbellek (Cache) değişkenleri
_cached_working_model = "gemini-2.5-flash"  # En hızlı ve en yaygın çalışan model varsayılan olarak seçildi
_cached_available_models = None

def get_available_models(api_key):
    """API anahtarının erişebildiği modelleri listeler ve önbelleğe alır."""
    global _cached_available_models
    if _cached_available_models is not None:
        return _cached_available_models

    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
        response = requests.get(url, verify=False, timeout=5)
        if response.status_code == 200:
            models_data = response.json()
            _cached_available_models = [m['name'].split('/')[-1] for m in models_data.get('models', []) if 'generateContent' in m.get('supportedGenerationMethods', [])]
            return _cached_available_models
    except Exception as e:
        print(f"Modeller listelenirken hata oluştu: {e}")
    return []

def ask_history_question(prompt: str, context_scenario: str = "") -> str:
    global _cached_working_model, _cached_available_models
    load_dotenv(override=True)
    api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key or "buraya" in api_key:
        return "[HATA] API Anahtarı eksik."

    # Tercih edilen model öncelik sırası
    preferred_order = [
        "gemini-2.5-flash",
        "gemini-2.5-flash-lite",
        "gemini-flash-latest",
        "gemini-3.5-flash",
        "gemini-2.0-flash",
        "gemini-1.5-flash"
    ]

    # Aday modelleri belirle
    candidates = []
    
    # 1. Eğer çalışan bir model önbelleğe alınmışsa, ilk olarak onu dene
    if _cached_working_model:
        candidates.append(_cached_working_model)
        for m in preferred_order:
            if m != _cached_working_model:
                candidates.append(m)
    else:
        # Önbellekte model yoksa API'den mevcut modelleri çek ve sırala
        available = get_available_models(api_key)
        
        def get_sort_key(model_name):
            for idx, pref in enumerate(preferred_order):
                if pref in model_name:
                    return idx
            if "flash" in model_name:
                return len(preferred_order)
            return len(preferred_order) + 1

        if not available:
            candidates = preferred_order
        else:
            candidates = sorted(available, key=get_sort_key)

    last_error = ""
    for model_name in candidates:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
        headers = {'Content-Type': 'application/json'}
        payload = {
            "contents": [{"parts": [{"text": f"{SYSTEM_INSTRUCTION}\n\n[Soru: {prompt}]"}]}]
        }

        try:
            # İstek zaman aşımını 7 saniyeye düşürerek olası tıkanmaları azaltıyoruz
            response = requests.post(url, headers=headers, data=json.dumps(payload), verify=False, timeout=7)
            if response.status_code == 200:
                result = response.json()
                # Başarılı yanıt veren modeli önbellek olarak kaydet
                if _cached_working_model != model_name:
                    print(f"[BASARILI] Calisan model guncellendi/kaydedildi: {model_name}")
                    _cached_working_model = model_name
                return result['candidates'][0]['content']['parts'][0]['text']
            
            error_msg = response.json().get('error', {}).get('message', 'Bilinmeyen Hata')
            last_error = f"{model_name}: {error_msg}"
            print(f"[UYARI] Model {model_name} basarisiz oldu: {error_msg}. Sonraki model deneniyor...")
            
            # Eğer önbellekteki model başarısız olduysa önbelleği sıfırla ki güncel liste sorgulansın
            if model_name == _cached_working_model:
                _cached_working_model = None
                _cached_available_models = None
                
            continue
        except Exception as e:
            last_error = f"{model_name}: {str(e)}"
            print(f"[UYARI] Model {model_name} hata verdi: {e}. Sonraki model deneniyor...")
            
            if model_name == _cached_working_model:
                _cached_working_model = None
                _cached_available_models = None
                
            continue

    if "404" in last_error or "not found" in last_error.lower():
        available = get_available_models(api_key)
        return f"[HATA] Model bulunamadi. Anahtarinizin erisebildigi modeller: {available if available else 'Tespit edilemedi'}. Lutfen AI Studio'dan yeni bir anahtar almayi deneyin."
    
    return f"[HATA] Hata: {last_error}"

if __name__ == "__main__":
    print(ask_history_question("Merhaba"))
