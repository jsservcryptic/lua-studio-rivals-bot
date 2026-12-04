import os, discord
from discord.ext import commands
from flask import Flask
import threading

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

YOUR_ID = 1407065909654323303
SCRIPTS = {
    "duels": {"name": "Duels Fork", "desc": "For this channel", "loadstring": 'loadstring(game:HttpGet("https://pixel-perfect-render-80435.lovable.app/raw/t/10618fce6b9b35ed92d2f2ca1a4e6"))()'},
}

@bot.event
async def on_ready():
    print(f"Online as {bot.user}")

@bot.command(name="find")
async def find(ctx, *, q=None):
    if not q: return
    q=q.lower()
    for k,v in SCRIPTS.items():
        if q in k or q in v["name"].lower():
            await ctx.send(embed=discord.Embed(title=v["name"], description=v["desc"], color=0xFFD400))
            load=v["loadstring"]
            await ctx.send(f"**Mobile:**\n`{load}`")
            await ctx.send(f"**PC:**\n```lua\n{load}\n```")
            return

@bot.command(name="list")
async def list_s(ctx):
    await ctx.send("\n".join([f"`{k}` - {v['name']}" for k,v in SCRIPTS.items()]))

app = Flask(__name__)
@app.route("/")
def home(): return "ONLINE"
threading.Thread(target=lambda: app.run(host="0.0.0.0", port=10000)).start()

bot.run(os.getenv("DISCORD_TOKEN"))
