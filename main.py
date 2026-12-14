import discord
import os
from discord.ext import commands
import datetime
from collections import defaultdict
from flask import Flask
from threading import Thread

app = Flask('')
@app.route('/')
def home():
    return "Bot is online!"
def run_web():
    app.run(host='0.0.0.0', port=10000)
Thread(target=run_web, daemon=True).start()

LIMIT_PER_DAY = 10
WORDS = ["didy"]

OWNER_ID = 1250319757698269288

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

counts = defaultdict(list)

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Logged in as {bot.user}")

@bot.event
async def on_message(message):
    if message.author.bot:
        return
    # OWNER BYPASS - you can say didy as much as you want
    if message.author.id == OWNER_ID:
        await bot.process_commands(message)
        return

    content = message.content.lower()
    today = datetime.date.today()
    for word in WORDS:
        if word in content:
            key = (message.author.id, word)
            counts[key] = [d for d in counts[key] if d == today]
            counts[key].append(today)
            total = len(counts[key])
            if total > LIMIT_PER_DAY:
                await message.delete()
                # Private DM + super fast delete in channel
                try:
                    await message.author.send(f"You already said '{word}' {LIMIT_PER_DAY} times today. No more. 🚫")
                except:
                    pass
                warn = await message.channel.send(f"{message.author.mention} you have no '{word}' left today. 🚫", delete_after=2)
                return
    await bot.process_commands(message)

@bot.tree.command(name="left", description="See how many didys you or someone else has left")
async def check_left(interaction: discord.Interaction, user: discord.Member = None):
    # If no user given, show your own. If you tag someone, show theirs.
    target = user or interaction.user
    today = datetime.date.today()
    lines = []
    for word in WORDS:
        key = (target.id, word)
        used = len([d for d in counts[key] if d == today])
        left = max(0, LIMIT_PER_DAY - used)
        lines.append(f"'{word}': {left} left today (used {used}/{LIMIT_PER_DAY})")
    await interaction.response.send_message(f"{target.display_name} has:\n" + "\n".join(lines), ephemeral=True)

@bot.tree.command(name="embed", description="Send an embed (owner only)")
async def send_embed(interaction: discord.Interaction, title: str, description: str, color: str = "blue"):
    if interaction.user.id != OWNER_ID:
        await interaction.response.send_message("Nope, only the owner can do that. ❌", ephemeral=True)
        return
    colors = {
        "red": 0xFF0000,
        "blue": 0x0000FF,
        "green": 0x00FF00,
        "yellow": 0xFFFF00,
        "purple": 0x800080,
        "pink": 0xFFC0CB,
        "black": 0x000000,
        "white": 0xFFFFFF,
        "orange": 0xFFA500,
    }
    embed_color = colors.get(color.lower(), 0x0000FF)
    embed = discord.Embed(title=title, description=description, color=embed_color)
    embed.set_footer(text=f"Sent by {interaction.user.display_name}")
    await interaction.response.send_message("Embed sent! ✅", ephemeral=True)
    await interaction.channel.send(embed=embed)

bot.run(os.getenv("TOKEN"))
