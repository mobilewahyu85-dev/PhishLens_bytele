import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import telegram_bot


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"PhishLens Bot is running!")

    def log_message(self, format, *args):
        return


def run_health_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()


if __name__ == "__main__":
    t = threading.Thread(target=run_health_server, daemon=True)
    t.start()
    print("Health server aktif, menjalankan bot Telegram...")
    if hasattr(telegram_bot, "run"):
        telegram_bot.run()
