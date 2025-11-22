import os
import requests
from dotenv import load_dotenv

load_dotenv()

HEALTH_BOT_TOKEN = os.getenv("HEALTH_BOT_TOKEN")

# Get updates from the health bot
response = requests.get(
    f"https://api.telegram.org/bot{HEALTH_BOT_TOKEN}/getUpdates"
)
print(response.json())