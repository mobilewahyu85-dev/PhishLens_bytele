import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()

from heuristics import analyze_input
from llm_explainer import explain
from main import format_report

TELEGRAM_API = "https://api.telegram.org"

START_TEXT = (
    "Bot PhishLens siap!\n\n"
    "Kirimkan URL atau teks pesan, dan bot akan menjalankan deteksi phishing/penipuan\n"
    "(misal: kurir paket, file .apk, pinjol, promo palsu) lalu mengirimkan laporan:\n"
    "- Skor (0-100)\n- Tingkat (AMAN / WASPADA / BAHAYA)\n- Daftar temuan\n- Penjelasan & saran tindakan"
)

HELP_TEXT = (
    "Cara pakai Bot PhishLens:\n"
    "1. Kirim /start untuk panduan.\n"
    "2. Kirim /help untuk panduan.\n"
    "3. Kirim URL atau teks pesan apa pun, lalu bot akan menganalisis memakai heuristik lokal\n"
    "   plus penjelasan LLM (OpenRouter) bila tersedia, lalu mengirimkan laporan rapi."
)


def get_token():
    return os.getenv("TELEGRAM_BOT_TOKEN", "").strip()


def get_updates(token, offset=None, timeout=30):
    url = f"{TELEGRAM_API}/bot{token}/getUpdates"
    params = {"timeout": timeout}
    if offset is not None:
        params["offset"] = offset
    resp = requests.get(url, params=params, timeout=timeout + 5)
    resp.raise_for_status()
    data = resp.json()
    if not data.get("ok"):
        raise RuntimeError(data.get("description", "getUpdates gagal"))
    return data.get("result", [])


def send_message(token, chat_id, text):
    url = f"{TELEGRAM_API}/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": text[:4000]}
    try:
        resp = requests.post(url, json=payload, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if not data.get("ok"):
            print("Gagal kirim pesan ke Telegram: " + str(data.get("description")))
    except Exception as e:
        print("Error saat mengirim pesan ke Telegram: " + str(e))


def analyze_and_explain(text):
    result = analyze_input(text)
    explanation = explain(result["findings"], url=result["url"], text=result["text"])
    return format_report(result, explanation)


def handle_update(update, token):
    msg = update.get("message") or update.get("edited_message") or update.get("channel_post")
    if not msg:
        return
    chat_id = msg.get("chat", {}).get("id")
    text = msg.get("text") or msg.get("caption") or ""
    if not text:
        return
    text = text.strip()
    if text.startswith("/"):
        if text.startswith("/start"):
            send_message(token, chat_id, START_TEXT)
        else:
            send_message(token, chat_id, HELP_TEXT)
        return
    report = analyze_and_explain(text)
    send_message(token, chat_id, report)


def run():
    token = get_token()
    if not token:
        print("TELEGRAM_BOT_TOKEN belum di-set. Isi di .env atau environment.")
        return
    offset = None
    while True:
        try:
            updates = get_updates(token, offset=offset, timeout=30)
        except Exception as e:
            print("Gagal mengambil update (mungkin jaringan): " + str(e))
            time.sleep(5)
            continue
        if not updates:
            time.sleep(1)
            continue
        for upd in updates:
            if "update_id" in upd:
                offset = upd["update_id"] + 1
            try:
                handle_update(upd, token)
            except Exception as e:
                print("Error saat memproses update: " + str(e))


if __name__ == "__main__":
    run()