import os
from threading import Thread
import discord
from discord import app_commands
from flask import Flask

app = Flask(__name__)

@app.route('/')
def home():
    return "Kingvon06 is online!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

TOKEN = os.environ.get("DISCORD_TOKEN", "").strip()
intents = discord.Intents.default()
bot = discord.Client(intents=intents)
tree = app_commands.CommandTree(bot)

@bot.event
async def on_ready():
    await tree.sync()
    print(f"Kingvon06 ออนไลน์แล้ว: {bot.user}")

@tree.command(name="ping", description="ตรวจสอบสถานะบอท")
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message("Kingvon06 ออนไลน์แล้ว! พร้อมให้บริการ")

@tree.command(name="hello", description="ทักทายผู้ใช้")
async def hello(interaction: discord.Interaction):
    await interaction.response.send_message(f"สวัสดี {interaction.user.mention}!")

@tree.command(name="info", description="ดูข้อมูลบอท")
async def info(interaction: discord.Interaction):
    await interaction.response.send_message("Kingvon06 เวอร์ชัน 1.0 กำลังทำงานอยู่!")

keep_alive()
bot.run(TOKEN)
