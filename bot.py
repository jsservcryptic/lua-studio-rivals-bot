import time
import discord

token = os.getenv("DISCORD_TOKEN")

while True:
    try:
        bot.run(token)
    except discord.errors.HTTPException as e:
        if e.status == 429:
            print("Rate limited (429) by Discord. Waiting 10 minutes before retrying...")
            time.sleep(600)
        else:
            print(f"HTTPException ({e.status}): {e}. Retrying in 60s...")
            time.sleep(60)
    except Exception as e:
        print(f"Bot crashed: {e}. Retrying in 60s...")
        time.sleep(60)
