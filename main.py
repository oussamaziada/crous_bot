import asyncio
import os

import requests 
from dotenv import load_dotenv
from telegram import Bot

from constants.payloads import API_PAYLOAD

load_dotenv()

# Main bot credentials
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
CHANNEL_CHAT_ID = os.getenv("CHANNEL_CHAT_ID")

# Health monitor bot credentials
# Health monitor bot credentials
HEALTH_BOT_TOKEN = os.getenv("HEALTH_BOT_TOKEN")
HEALTH_CHAT_ID = os.getenv("HEALTH_CHAT_ID")
NEW_HEALTH_CHANNEL_CHAT_ID = os.getenv("NEW_HEALTH_CHANNEL_CHAT_ID")  # Add this line

# API endpoint
API_URL = "https://trouverunlogement.lescrous.fr/api/fr/search/44"

# Polling intervals
POLL_INTERVAL = 20  # Monitor interval
HEALTH_INTERVAL = 300  # Health message interval (5 minutes)

# Store the previous total value
previous_total = None

# Initialize bots
main_bot = Bot(token=TELEGRAM_TOKEN)
health_bot = Bot(token=HEALTH_BOT_TOKEN)


def fetch_data():
    """
    Send a POST request to the API and return the response data.
    """
    try:
        response = requests.post(API_URL, json=API_PAYLOAD)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"API error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Error fetching data: {e}")
    return None


async def send_telegram_message(bot, chat_ids, message):
    """
    Send a message via Telegram asynchronously to multiple chat IDs.
    """
    if not isinstance(chat_ids, list):
        chat_ids = [chat_ids]  # Ensure chat_ids is a list

    for chat_id in chat_ids:
        try:
            await bot.send_message(chat_id=chat_id, text=message)
            print(f"Telegram message sent to {chat_id}: {message}")
        except Exception as e:
            print(f"Error sending Telegram message to {chat_id}: {e}")


async def monitor_total_value():
    """
    Monitor the total.value field and send a Telegram notification if it changes,
    including all residence names, addresses, and links in a formatted alert.
    Alerts for Paris addresses will notify if they reappear after disappearing.
    """
    global previous_total
    notified_paris_addresses = set()  # Track notified Paris addresses

    while True:
        data = fetch_data()
        if data:
            try:
                current_total = data["results"]["total"]["value"]
                # Check if total.value has changed
                if current_total != previous_total:
                    previous_total = current_total
                    # Start a well-formatted notification message
                    message = f"🚨 •Total Value Update• 🚨\n\n"
                    message += f"🔢 •New Total Value•: {current_total}\n\n"
                    message += "🏢 •List of Residences•:\n\n"

                    # Include all residence names, addresses, and links in the message
                    items = data["results"]["items"]
                    residences_info = []
                    current_paris_addresses = {}  # Track Paris addresses in the current data with names
                    for item in items:
                        residence = item.get("residence", {})
                        name = residence.get("label", "Unknown Name")
                        address = residence.get("address", "Unknown Address")
                        id_ = item.get("id", "Unknown ID")
                        link = f"https://trouverunlogement.lescrous.fr/tools/42/accommodations/{id_}"

                        residences_info.append(f"🏠 •{name}•\n📍 {address}\n🔗 [View Residence]\nLink: {link}\n")

                        # Track current Paris addresses with names
                        if "strasbourg" in address.lower():
                            current_paris_addresses[address] = (name, link)

                    # Combine all residence info into the message
                    message += "\n".join(residences_info)
                    await send_telegram_message(main_bot, [TELEGRAM_CHAT_ID, CHANNEL_CHAT_ID], message)

                    # Notify for new Paris addresses and reset notifications for reappeared ones
                    new_paris_addresses = {
                        address: (name, link)
                        for address, (name, link) in current_paris_addresses.items()
                        if address not in notified_paris_addresses
                    }

                    if new_paris_addresses:
                        # Format the special alert for Paris addresses
                        paris_alert = "🌟 •Special Alert: Residences in Paris• 🌟\n\n"
                        for address, (name, link) in new_paris_addresses.items():
                            paris_alert += f"🏢 •{name}•\n📍 {address}\n🔗 [View Residence]({link})\n\n"

                        await send_telegram_message(main_bot, [TELEGRAM_CHAT_ID, CHANNEL_CHAT_ID], paris_alert)

                    # Update notified_paris_addresses to only include currently fetched Paris addresses
                    notified_paris_addresses = set(current_paris_addresses.keys())

            except KeyError:
                print("Key 'results->total->value' or other fields not found in API response.")
        else:
            print("Failed to fetch data from API.")

        await asyncio.sleep(POLL_INTERVAL)


async def health_monitor():
    """
    Periodically send a health message to the health monitor bot with the current number of CROUS entries
    and a formatted list of all residence names, addresses, and links.
    """
    while True:
        try:
            data = fetch_data()
            if data:
                current_total = data["results"]["total"]["value"]

                # Initialize the health message
                health_message = (
                    "✅ •Health Check• ✅\n\n"
                    "The bot is alive and functioning correctly! 🚀\n\n"
                    f"🔢 •Current CROUS Count•: {current_total}\n\n"
                    "🏢 •List of Residences•:\n\n"
                )

                # Include all residence names, addresses, and links
                items = data["results"]["items"]
                residences_info = []
                for item in items:
                    residence = item.get("residence", {})
                    name = residence.get("label", "Unknown Name")
                    address = residence.get("address", "Unknown Address")
                    id_ = item.get("id", "Unknown ID")
                    link = f"https://trouverunlogement.lescrous.fr/tools/42/accommodations/{id_}"

                    residences_info.append(f"🏠 •{name}•\n📍 {address}\n🔗 [View Residence]({link})\n")

                # Add the residence info to the health message
                health_message += "\n".join(residences_info)

                # Send health message to both the private chat and the new channel
                await send_telegram_message(health_bot, [HEALTH_CHAT_ID, NEW_HEALTH_CHANNEL_CHAT_ID], health_message)
            else:
                # If data fetching fails
                health_message = (
                    "⚠️ •Health Check• ⚠️\n\n"
                    "The bot is alive but failed to fetch data from the API. ❌"
                )
                await send_telegram_message(health_bot, [HEALTH_CHAT_ID, NEW_HEALTH_CHANNEL_CHAT_ID], health_message)
        except Exception as e:
            print(f"Error in health monitor: {e}")

        await asyncio.sleep(HEALTH_INTERVAL)

async def main():
    """
    Run the monitoring and health monitor tasks concurrently.
    """
    monitor_task = asyncio.create_task(monitor_total_value())
    health_task = asyncio.create_task(health_monitor())

    await asyncio.gather(monitor_task, health_task)


if __name__ == "__main__":
    print("Monitoring started with health check. Press Ctrl+C to stop.")
    asyncio.run(main())