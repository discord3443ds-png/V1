# main.py
# requirements: fastapi uvicorn discord.py

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
import discord
from discord.ext import commands
import os
import threading

TOKEN = os.environ.get("DISCORD_TOKEN")  # auf Koyeb als ENV setzen!

# globaler Zustand: alle Clients lesen diese Flags
global_state = {
    "fly": False
}

app = FastAPI()

class CommandUpdate(BaseModel):
    fly: bool | None = None

@app.get("/nullix/global")
def get_global_state():
    # wird von allen Roblox-Scripts gelesen
    return global_state

@app.post("/nullix/global")
def update_global_state(cmd: CommandUpdate):
    if cmd.fly is not None:
        global_state["fly"] = cmd.fly
    return global_state

# --- Discord Bot ---

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"Bot als {bot.user} eingeloggt.")

@bot.tree.command(name="fly", description="Schaltet global Fly an/aus für alle Nullix-Clients.")
async def fly_cmd(interaction: discord.Interaction, state: str):
    """
    Slash-Command /fly <on|off>
    """
    s = state.lower()
    val = s in ("on", "true", "1", "an", "ein")
    # Zustand setzen
    update_global_state(CommandUpdate(fly=val))
    await interaction.response.send_message(f"Global Fly = {val}", ephemeral=False)

# sync der Slash Commands
@bot.event
async def setup_hook():
    await bot.tree.sync()
    print("Slash-Commands synchronisiert.")

if __name__ == "__main__":
    # API in Thread starten
    def start_api():
        uvicorn.run(app, host="0.0.0.0", port=8000)
    threading.Thread(target=start_api, daemon=True).start()

    # Bot starten
    bot.run(TOKEN)