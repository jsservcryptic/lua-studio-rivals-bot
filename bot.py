import json
import os
import threading
import time
import discord
from discord import app_commands
from discord.ext import commands
from flask import Flask

SCRIPTS_FILE = "scripts.json"

DEFAULT_SCRIPTS = {
    "duels": {
        "name": "LUA STUDIO-DUELS",
        "game": "Rivals",
        "desc": "Challenge other members, test your skills, and prove yourself in intense 1v1 battles.",
        "loadstring": 'loadstring(game:HttpGet("https://pixel-perfect-render-80435.lovable.app/raw/t/10618fce6b9b35ed92d2f2ca1a4e6"))()',
    },
    "antibat": {
        "name": "LUA STUDIO-ANTI BAT",
        "game": "Steal a Brainrot",
        "desc": "designed to help protect your gameplay experience",
        "loadstring": 'loadstring(game:HttpGet("PUT_YOUR_LOADSTRING_HERE"))()',
    },
    "anim": {
        "name": "LUA STUDIO-ANIM CHANGER",
        "game": "Universal",
        "desc": "witch up your look, find your preferred animations, and give your character a unique feel!",
        "loadstring": 'loadstring(game:HttpGet("PUT_YOUR_LOADSTRING_HERE"))()',
    },
    "anti tp": {
        "name": "LUA STUDIO-ANTI TP BAT",
        "game": "Steal a Brainrot",
        "desc": "Protect your gameplay against unwanted teleportation bats.",
        "loadstring": 'loadstring(game:HttpGet("PUT_YOUR_LOADSTRING_HERE"))()',
    },
    "tp bat": {
        "name": "LUA STUDIO-TP BAT",
        "game": "Steal a Brainrot",
        "desc": "Explore TP Bat scripts and tools designed for quick teleportation.",
        "loadstring": 'loadstring(game:HttpGet("PUT_YOUR_LOADSTRING_HERE"))()',
    },
    "lagger": {
        "name": "LUA STUDIO-LAGGER",
        "game": "Universal",
        "desc": "Explore lagger scripts designed to affect game performance and create lag-based effects.",
        "loadstring": 'loadstring(game:HttpGet("PUT_YOUR_LOADSTRING_HERE"))()',
    },
    "auto grab": {
        "name": "LUA STUDIO-AUTO GRAB",
        "game": "Steal a Brainrot",
        "desc": "Automate your grabbing experience with our Auto Grab scripts",
        "loadstring": 'loadstring(game:HttpGet("https://raw.githubusercontent.com/Cryptic351/luastudio14/refs/heads/main/(33).lua"))()',
    },
    "aimbot": {
        "name": "LUA STUDIO-AIMBOT",
        "game": "Steal a Brainrot",
        "desc": "steal a brainrot",
        "loadstring": 'loadstring(game:HttpGet("PUT_YOUR_LOADSTRING_HERE"))()',
    },
}


def load_scripts() -> dict:
    if os.path.exists(SCRIPTS_FILE):
        try:
            with open(SCRIPTS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
        except Exception as e:
            print(f"Failed to load {SCRIPTS_FILE}, using defaults: {e}")
    return {k: dict(v) for k, v in DEFAULT_SCRIPTS.items()}


def save_scripts(data: dict) -> None:
    try:
        with open(SCRIPTS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Failed to save {SCRIPTS_FILE}: {e}")


SCRIPTS = load_scripts()

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

OWNER_IDS = {1407065909654323303, 1486741097169424427}


async def check_owner(interaction: discord.Interaction) -> bool:
    if interaction.user.id in OWNER_IDS:
        return True
    return await bot.is_owner(interaction.user)


@bot.event
async def on_ready():
    try:
        synced = await bot.tree.sync()
        print(f"Online as {bot.user} | Synced {len(synced)} slash command(s)")
    except Exception as e:
        print(f"Failed to sync slash commands: {e}")


async def script_autocomplete(
    interaction: discord.Interaction,
    current: str,
) -> list[app_commands.Choice[str]]:
    current_lower = current.lower()
    choices = []
    for key, data in SCRIPTS.items():
        game_label = data.get("game", "Universal")
        label = f"[{game_label}] {key} — {data['name']}"
        if (
            current_lower in key.lower()
            or current_lower in data["name"].lower()
            or current_lower in game_label.lower()
        ):
            choices.append(app_commands.Choice(name=label[:100], value=key))
    return choices[:25]


async def game_autocomplete(
    interaction: discord.Interaction,
    current: str,
) -> list[app_commands.Choice[str]]:
    current_lower = current.lower()
    games = sorted({data.get("game", "Universal") for data in SCRIPTS.values()})
    choices = [
        app_commands.Choice(name=g[:100], value=g)
        for g in games
        if current_lower in g.lower()
    ]
    return choices[:25]


@bot.tree.command(name="add", description="Add a new script to the bot (Owner only)")
@app_commands.describe(
    key="Short lookup keyword (e.g. speed, desync)",
    name="Display title (e.g. LUA STUDIO-SPEED)",
    game="Game name (e.g. Rivals, Steal a Brainrot, Universal)",
    desc="Short description shown in /list and /find",
    loadstring="Full Lua loadstring code",
)
async def slash_add(
    interaction: discord.Interaction,
    key: str,
    name: str,
    game: str,
    desc: str,
    loadstring: str,
):
    if not await check_owner(interaction):
        await interaction.response.send_message(
            "Only the bot owner can use `/add`.", ephemeral=True
        )
        return

    clean_key = key.strip().lower()
    if not clean_key:
        await interaction.response.send_message("Key cannot be empty.", ephemeral=True)
        return

    clean_game = game.strip() or "Universal"
    SCRIPTS[clean_key] = {
        "name": name.strip(),
        "game": clean_game,
        "desc": desc.strip(),
        "loadstring": loadstring.strip(),
    }
    save_scripts(SCRIPTS)

    embed = discord.Embed(
        title="Script Added",
        description=(
            f"**{SCRIPTS[clean_key]['name']}** • `{clean_game}`\n"
            f"`/find {clean_key}` - {SCRIPTS[clean_key]['desc']}"
        ),
        color=0xFFD400,
    )
    embed.set_footer(text="Yellow & Black | Pixel Logo | Fade-In")
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="delete", description="Delete a script from the bot (Owner only)")
@app_commands.describe(key="Exact script key to remove (e.g. duels, lagger)")
@app_commands.autocomplete(key=script_autocomplete)
async def slash_delete(interaction: discord.Interaction, key: str):
    if not await check_owner(interaction):
        await interaction.response.send_message(
            "Only the bot owner can use `/delete`.", ephemeral=True
        )
        return

    clean_key = key.strip().lower()
    if clean_key not in SCRIPTS:
        await interaction.response.send_message(
            f"No script with key `{key}` found.",
            ephemeral=True,
        )
        return

    removed = SCRIPTS.pop(clean_key)
    save_scripts(SCRIPTS)

    embed = discord.Embed(
        title="Script Deleted",
        description=f"Removed **{removed['name']}** (`{clean_key}`).",
        color=0xFFD400,
    )
    embed.set_footer(text="Yellow & Black | Pixel Logo | Fade-In")
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="find", description="Find a script by name/keyword or game")
@app_commands.describe(
    name="Script name or keyword (e.g. duels, antibat, lagger)",
    game="Optional game name filter (e.g. Rivals, Steal a Brainrot)",
)
@app_commands.autocomplete(name=script_autocomplete, game=game_autocomplete)
async def slash_find(
    interaction: discord.Interaction,
    name: str,
    game: str | None = None,
):
    q = name.strip().lower()
    g_filter = game.strip().lower() if game else None

    matched = None
    for key, data in SCRIPTS.items():
        data_game = data.get("game", "Universal").lower()
        if g_filter and g_filter not in data_game:
            continue
        if (
            q == key.lower()
            or q in key.lower()
            or q in data["name"].lower()
            or q in data_game
        ):
            matched = data
            break

    if not matched:
        filter_msg = f" for game `{game}`" if game else ""
        await interaction.response.send_message(
            f"No script found matching `{name}`{filter_msg}. Use `/list` to see all available scripts.",
            ephemeral=True,
        )
        return

    game_tag = matched.get("game", "Universal")
    load = matched["loadstring"]
    embed = discord.Embed(
        title=f"💛 {matched['name']}",
        description=(
            f"**Game:** `{game_tag}`\n"
            f"{matched['desc']}\n\n"
            f"📱 **Mobile** 1-tap\n"
            f"`{load}`\n\n"
            f"💻 **PC / Normal**\n"
            f"```lua\n{load}\n```"
        ),
        color=0xFFD400,
    )
    embed.set_footer(text="LUA STUDIO ON TOP | IM TOO GOOD")
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="list", description="Show all available LUA STUDIO scripts")
async def slash_list(interaction: discord.Interaction):
    lines = ["Use `/find <name>` - No more scrolling 20 channels\n"]
    for key, data in SCRIPTS.items():
        game_tag = data.get("game", "Universal")
        lines.append(
            f"**{data['name']}** (`{game_tag}`)\n`/find {key}` - {data['desc']}"
        )

    embed = discord.Embed(
        title="LUA STUDIO - ALL SCRIPTS",
        description="\n\n".join(lines),
        color=0xFFD400,
    )
    embed.set_footer(text="Yellow & Black | Pixel Logo | Fade-In")
    await interaction.response.send_message(embed=embed)


app = Flask(__name__)


@app.route("/")
def home():
    return "ONLINE"


def run_flask():
    port = int(os.getenv("PORT", 10000))
    app.run(host="0.0.0.0", port=port, use_reloader=False)


threading.Thread(target=run_flask, daemon=True).start()

token = (os.getenv("DISCORD_TOKEN") or "").strip()
if not token:
    raise RuntimeError("DISCORD_TOKEN environment variable is missing or empty.")

while True:
    try:
        bot.run(token)
        break
    except discord.HTTPException as e:
        if e.status == 429:
            print("Hit Discord 429 rate limit on startup. Waiting 300s before retry...")
            time.sleep(300)
        else:
            print(f"Discord HTTPException ({e.status}): {e}. Retrying in 30s...")
            time.sleep(30)
    except Exception as e:
        print(f"Unexpected error running bot: {e}. Retrying in 15s...")
        time.sleep(15)
