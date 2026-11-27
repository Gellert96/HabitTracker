import requests
from django.conf import settings


def send_telegram_message(chat_id, message):
    token = settings.TELEGRAM_BOT_TOKEN

    if not token:
        raise ValueError("Telegram bot token is not configured")

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    response = requests.post(
        url,
        json={
            "chat_id": chat_id,
            "text": message,
        },
        timeout=10,
    )

    response.raise_for_status()
    return response.json()
