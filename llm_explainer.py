import os
import requests
from dotenv import load_dotenv

load_dotenv()

DEFAULT_MODEL = "openrouter/free"
API_URL = "https://openrouter.ai/api/v1/chat/completions"


def get_api_key():
    return os.getenv("OPENROUTER_API_KEY", "").strip()


def build_prompt(findings, url=None, text=None):
    lines = ["Anda adalah ahli keamanan siber."]
    lines.append("Berikut temuan deteksi lokal dari PhishLens:")
    for f in findings:
        lines.append("- " + f)
    lines.append(
        "Berikan penjelasan singkat (2-4 kalimat) dan saran tindakan "
        "dalam bahasa Indonesia yang mudah dipahami orang awam."
    )
    return "\n".join(lines)


def fallback_explanation(findings, url=None, text=None):
    lines = [
        "Tidak dapat menjalankan penjelasan LLM (API key kosong atau request gagal).",
        "Hasil yang ditampilkan di bawah ini berdasarkan analisis heuristik lokal:",
    ]
    for f in findings:
        lines.append("- " + f)
    lines.append(
        "Saran umum: jangan klik tautan yang mencurigakan, jangan unduh file .apk "
        "dari sumber tidak resmi, dan hubungi pihak resmi jika ada indikasi penipuan."
    )
    return "\n".join(lines)


def explain(findings, url=None, text=None):
    key = get_api_key()
    if not key:
        return fallback_explanation(findings, url, text)
    payload = {
        "model": os.getenv("OPENROUTER_MODEL", DEFAULT_MODEL),
        "messages": [{"role": "user", "content": build_prompt(findings, url, text)}],
        "temperature": 0.2,
    }
    headers = {
        "Authorization": "Bearer " + key,
        "Content-Type": "application/json",
        "HTTP-Referer": "PhishLens",
        "X-Title": "PhishLens",
    }
    try:
        resp = requests.post(API_URL, json=payload, headers=headers, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        content = data["choices"][0]["message"]["content"]
        return content.strip()
    except Exception:
        return fallback_explanation(findings, url, text)
