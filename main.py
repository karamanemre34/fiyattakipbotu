import time
import requests
from bs4 import BeautifulSoup
from flask import Flask
import threading

# --- TELEGRAM BİLGİLERİNİZ ---
TELEGRAM_BOT_TOKEN = "8791954858:AAGOQzgez1OjLeRmJhIVqkDB2Ex9xuJQUlc"
TELEGRAM_CHAT_ID = "520703467"
URUN_URL = "https://www.cardverse.cz/destined-rivals-elite-trainer-box-akryl/"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

# --- WEB SUNUCUSU (7/24 Uyanık kalmak için) ---
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot 7/24 Çalışıyor ve Aktif!"

def keep_alive():
    app.run(host='0.0.0.0', port=8080)

# --- BOT FONKSİYONLARI ---
def telegram_mesaj_gonder(mesaj):
    api_url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    try:
        requests.post(api_url, data={"chat_id": TELEGRAM_CHAT_ID, "text": mesaj}, timeout=10)
    except:
        pass

def urun_bilgisi_al():
    try:
        response = requests.get(URUN_URL, headers=HEADERS, timeout=15)
        soup = BeautifulSoup(response.text, "html.parser")
        price_tag = soup.select_one(".price-final-holder, .p-final-price, [itemprop='price'], .price")
        fiyat = price_tag.get_text(strip=True) if price_tag else None
        
        availability_tag = soup.select_one(".availability-value, .availability, .p-availability, .stock")
        stok_durumu = availability_tag.get_text(strip=True) if availability_tag else "Bilinmiyor"
        
        return fiyat, stok_durumu
    except:
        return None, None

def bot_dongusu():
    eski_fiyat, eski_stok = None, None
    telegram_mesaj_gonder("🚀 Bulut Sunucu (Render) üzerinden Cardverse takibi başlatıldı!")
    
    while True:
        guncel_fiyat, guncel_stok = urun_bilgisi_al()
        if guncel_fiyat:
            if eski_fiyat is None and eski_stok is None:
                eski_fiyat, eski_stok = guncel_fiyat, guncel_stok
            else:
                if guncel_fiyat != eski_fiyat or guncel_stok != eski_stok:
                    mesaj = (f"🚨 GÜNCELLEME!\n\n💰 Fiyat: {eski_fiyat} ➡️ {guncel_fiyat}\n"
                             f"📦 Stok: {eski_stok} ➡️ {guncel_stok}\n\n🔗 Link: {URUN_URL}")
                    telegram_mesaj_gonder(mesaj)
                    eski_fiyat, eski_stok = guncel_fiyat, guncel_stok
        time.sleep(30)

if __name__ == "__main__":
    # Web sunucusunu arka planda başlat
    t = threading.Thread(target=keep_alive)
    t.start()
    # Bot döngüsünü başlat
    bot_dongusu()
