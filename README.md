# Telegram CROUS Bot

A simple Telegram bot that monitors CROUS student housing availability and sends you notifications when new apartments pop up.

## Quick Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Create a `.env` file** with your Telegram bot tokens and chat IDs:
   ```env
   TELEGRAM_TOKEN=your_main_bot_token
   TELEGRAM_CHAT_ID=your_chat_id
   CHANNEL_CHAT_ID=your_channel_id
   HEALTH_BOT_TOKEN=your_health_bot_token
   HEALTH_CHAT_ID=your_health_chat_id
   NEW_HEALTH_CHANNEL_CHAT_ID=your_health_channel_id
   ```

   Get your bot tokens from [@BotFather](https://t.me/botfather) and chat IDs from [@userinfobot](https://t.me/userinfobot).

3. **Run it:**
   ```bash
   python main.py
   ```

That's it! The bot checks for new apartments every 20 seconds and sends you a message when something changes.

## Changing the Location

Right now it's set to scrape apartments in Paris. To change it to another city in France, edit `constants/payloads.py`:

```python
"location": [
    {"lon": 1.4462445, "lat": 49.241431},  # Southwest corner
    {"lon": 3.5592208, "lat": 48.1201456}  # Northeast corner
],
```

These coordinates define a bounding box (rectangle) around the area you want to search. Here are some examples:

**Lyon:**
```python
"location": [
    {"lon": 4.75, "lat": 45.70},   # Southwest corner
    {"lon": 4.90, "lat": 45.80}    # Northeast corner
],
```

**Marseille:**
```python
"location": [
    {"lon": 5.30, "lat": 43.20},   # Southwest corner
    {"lon": 5.50, "lat": 43.35}    # Northeast corner
],
```

**Toulouse:**
```python
"location": [
    {"lon": 1.35, "lat": 43.55},   # Southwest corner
    {"lon": 1.50, "lat": 43.65}    # Northeast corner
],
```

To find coordinates for any city, just go the crous website and select what area you searching for exactly and get the coordinates from the url

## How It Works

- Checks the CROUS API every 20 seconds
- Sends you a message when the number of available apartments changes
- Sends a health check every 5 minutes to confirm it's still running
- Highlights Paris addresses with special alerts (you can modify this in `main.py` if you want alerts for a different city)

## Notes

- The bot needs to stay running to work (it's polling the API)
- Make sure your `.env` file is in `.gitignore` so you don't commit your tokens
- The API endpoint in `main.py` uses region 42 - you might need to change this for different regions
