# PhishLens

Tool deteksi indikasi phishing dan penipuan berbasis Python (CLI & Bot Telegram) yang ringan untuk Android Termux. Menggabungkan analisis heuristik lokal dan penjelasan AI melalui OpenRouter.

## Fitur
- **Analisis Heuristik Lokal (`heuristics.py`)**: Cek URL shortener, ekstensi `.apk`, IP address langsung di URL, typosquatting domain populer, dan kata kunci urgency/social engineering bahasa Indonesia.
- **Penjelasan AI (`llm_explainer.py`)**: Ringkasan dan saran tindakan bahasa Indonesia via OpenRouter (`openrouter/free`), dengan fallback otomatis ke heuristik jika API gagal atau limit.
- **CLI Interaktif (`main.py`)**: Cek URL atau teks pesan langsung dari terminal.
- **Bot Telegram (`telegram_bot.py`)**: Long polling ringan menggunakan `requests` tanpa library bot berat.

## Cara Setup & Menjalankan
1. Install dependensi:
   ```bash
   pip install -r requirements.txt
