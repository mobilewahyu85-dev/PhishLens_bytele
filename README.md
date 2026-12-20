# PhishLens

Bot Telegram berbasis Python untuk membantu mendeteksi indikasi phishing pada pesan teks dan tautan mencurigakan.

## Fitur Utama
- **Analisis Heuristik (`heuristics.py`)**: Mengecek pola URL dan indikator umum phishing.
- **Penjelasan AI (`llm_explainer.py`)**: Memberikan ringkasan risiko yang mudah dipahami menggunakan OpenRouter.
- **Integrasi Bot Telegram (`telegram_bot.py`)**: Siap menerima pesan langsung dari chat Telegram.
- **Health-Check Server (`server.py`)**: Menyediakan endpoint health-check pada port `10000` untuk kebutuhan container hosting.
- **Siap Docker**: Dilengkapi `Dockerfile` untuk deployment container (mis. Back4App Containers).

## Konfigurasi Environment
Salin `.env.example` menjadi `.env`, lalu isi variabel berikut:
- `TELEGRAM_BOT_TOKEN`: Token bot dari `@BotFather`
- `OPENROUTER_API_KEY`: API key dari OpenRouter
- `OPENROUTER_MODEL`: Default `openrouter/free`

## Menjalankan Secara Lokal
    pip install -r requirements.txt
    python3 server.py

## Catatan Keamanan
- Jangan pernah mengunggah file `.env` atau API key ke GitHub.
- Repositori ini dilindungi dengan pre-commit hook dari EnvGuard.
