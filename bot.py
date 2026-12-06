requests
import os
import time
import requests

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
API_TOKEN = os.getenv("ALERTS_API_TOKEN")

API_URL = "https://api.alerts.in.ua/v2/iot/active_air_raid_alerts_by_oblast.json"

REGIONS = {
    "Волинська область": 1,
    "Рівненська область": 17
}

previous = {}

def send_message(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={
        "chat_id": CHAT_ID,
        "text": message
    }, timeout=20).raise_for_status()

def check_alerts():
    response = requests.get(
        API_URL,
        headers={"Authorization": f"Bearer {API_TOKEN}"},
        timeout=20
    )
    response.raise_for_status()

    data = response.text.strip().strip('"')

    for region, index in REGIONS.items():
        status = data[index]

        if region not in previous:
            previous[region] = status
            if status in ("R", "Y", "P"):
                send_message(f"⚠️ УВАГА!\n{region}: активне попередження.")
            continue

        old = previous[region]

        if status != old:
            if status in ("R", "Y", "P"):
                send_message(
                    f"🚨 ПОВІТРЯНА ТРИВОГА / ЗАГРОЗА\n"
                    f"📍 {region}\n"
                    f"Статус: {status}"
                )
            elif status == "N" and old != "N":
                send_message(
                    f"✅ ВІДБІЙ ТРИВОГИ\n📍 {region}"
                )

        previous[region] = status

if __name__ == "__main__":
    while True:
        try:
            check_alerts()
        except Exception as error:
            print("Помилка:", error)

        time.sleep(65)
