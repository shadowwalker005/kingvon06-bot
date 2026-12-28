import json
import os
import random
from datetime import timedelta
from pathlib import Path
from threading import Thread
import discord
from discord import app_commands
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "Kingvon06 is online!"

def run_flask():
    app.run(host="0.0.0.0", port=8080)

def keep_alive():
    Thread(target=run_flask, daemon=True).start()

TOKEN = os.getenv("DISCORD_TOKEN", "").strip()
DATA_FILE = Path("xp_data.json")
BAD_WORDS = ["ไอ้สัส", "ควย", "เหี้ย", "เย็ด"]

def load_xp() -> dict:
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    return {}

def save_xp(data: dict) -> None:
    DATA_FILE.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

def get_level(xp: int) -> int:
    return (xp // 50) + 1

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)

@client.event
async def on_ready():
    await tree.sync()
    print(f"Kingvon06 is online as {client.user}")

@client.event
async def on_member_join(member: discord.Member):
    ch = member.guild.system_channel
    if ch:
        await ch.send(f"ยินดีต้อนรับ {member.mention} เข้าสู่เซิร์ฟเวอร์!")

@client.event
async def on_member_remove(member: discord.Member):
    ch = member.guild.system_channel
    if ch:
        await ch.send(f"{member.name} ออกจากเซิร์ฟเวอร์ไปแล้ว")

@client.event
async def on_message(message: discord.Message):
    if message.author.bot or not message.guild:
        return

    text_lower = message.content.lower()
    if any(w in text_lower for w in BAD_WORDS):
        await message.delete()
        await message.channel.send(f"{message.author.mention} ห้ามใช้คำไม่สุภาพนะ", delete_after=5)
        return

    data = load_xp()
    uid = str(message.author.id)
    old_xp = data.get(uid, 0)
    old_lv = get_level(old_xp)
    new_xp = old_xp + 10
    new_lv = get_level(new_xp)
    data[uid] = new_xp
    save_xp(data)

    if new_lv > old_lv:
        await message.channel.send(f"🎉 {message.author.mention} เลเวลอัปเป็น Lv.{new_lv} แล้ว!")

# --- พื้นฐาน ---
@tree.command(name="ping", description="เช็กการตอบสนองของบอท")
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message("Kingvon06 is online!")

@tree.command(name="hello", description="ทักทายบอท")
async def hello(interaction: discord.Interaction):
    await interaction.response.send_message(f"สวัสดี {interaction.user.mention}!")

@tree.command(name="info", description="แสดงข้อมูลเวอร์ชันของบอท")
async def info(interaction: discord.Interaction):
    await interaction.response.send_message("Kingvon06 เวอร์ชัน 1.0 กำลังทำงานอยู่!")

# --- ดูแลเซิร์ฟเวอร์ ---
@tree.command(name="kick", description="เตะสมาชิกออกจากเซิร์ฟเวอร์")
@app_commands.checks.has_permissions(kick_members=True)
async def kick(interaction: discord.Interaction, member: discord.Member, reason: str = "ไม่ระบุเหตุผล"):
    await member.kick(reason=reason)
    await interaction.response.send_message(f"เตะ {member.mention} แล้ว | เหตุผล: {reason}")

@tree.command(name="ban", description="แบนสมาชิกออกจากเซิร์ฟเวอร์")
@app_commands.checks.has_permissions(ban_members=True)
async def ban(interaction: discord.Interaction, member: discord.Member, reason: str = "ไม่ระบุเหตุผล"):
    await member.ban(reason=reason)
    await interaction.response.send_message(f"แบน {member.mention} แล้ว | เหตุผล: {reason}")

@tree.command(name="timeout", description="พักการใช้งานสมาชิกชั่วคราว (นาที)")
@app_commands.checks.has_permissions(moderate_members=True)
async def timeout(interaction: discord.Interaction, member: discord.Member, minutes: int = 10):
    until = discord.utils.utcnow() + timedelta(minutes=max(1, minutes))
    await member.timeout(until)
    await interaction.response.send_message(f"พัก {member.mention} เป็นเวลา {minutes} นาที")

@tree.command(name="clear", description="ลบข้อความล่าสุดในช่อง (1-100)")
@app_commands.checks.has_permissions(manage_messages=True)
async def clear(interaction: discord.Interaction, amount: int = 5):
    if not interaction.channel or not hasattr(interaction.channel, "purge"):
        await interaction.response.send_message("ลบในช่องนี้ไม่ได้", ephemeral=True)
        return
    amount = max(1, min(amount, 100))
    await interaction.response.defer(ephemeral=True)
    deleted = await interaction.channel.purge(limit=amount)
    await interaction.followup.send(f"ลบไปแล้ว {len(deleted)} ข้อความ", ephemeral=True)

# --- สมาชิก & XP ---
@tree.command(name="profile", description="ดูข้อมูลสมาชิก")
async def profile(interaction: discord.Interaction, member: discord.Member = None):
    target = member or interaction.user
    xp = load_xp().get(str(target.id), 0)
    await interaction.response.send_message(f"ผู้ใช้: {target.mention} | ID: {target.id} | XP: {xp} | Lv.{get_level(xp)}")

@tree.command(name="rank", description="ดูระดับและค่าประ
