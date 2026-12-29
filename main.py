import os
import random
from typing import Optional

import aiohttp
from aiohttp import web
import discord
from discord import app_commands
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN")
if not TOKEN:
    raise RuntimeError("ไม่พบ DISCORD_TOKEN กรุณาตั้งค่าใน Render")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True  # ต้องเปิด Server Members Intent ใน Developer Portal ด้วย


class Kingvon06(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.web_runner: Optional[web.AppRunner] = None

    async def setup_hook(self):
        # เปิดหน้าเว็บให้ Render ตรวจสอบบริการ
        app = web.Application()

        async def home(request):
            return web.Response(text="Kingvon06 is running!")

        app.router.add_get("/", home)
        self.web_runner = web.AppRunner(app)
        await self.web_runner.setup()
        port = int(os.getenv("PORT", "10000"))
        site = web.TCPSite(self.web_runner, "0.0.0.0", port)
        await site.start()

        # ซิงก์ Slash Commands (ถ้าอยากไวในเซิร์ฟเดียว ใช้ Guild Object ได้)
        await self.tree.sync()

    async def close(self):
        if self.web_runner:
            await self.web_runner.cleanup()
        await super().close()


bot = Kingvon06()


@bot.event
async def on_ready():
    print(f"Kingvon06 ออนไลน์แล้ว: {bot.user}")


@bot.tree.command(name="ping", description="ตรวจสอบสถานะบอท")
async def ping(interaction: discord.Interaction):
    latency_ms = round(bot.latency * 1000)
    await interaction.response.send_message(f"Kingvon06 ออนไลน์แล้ว! ({latency_ms} ms)")


@bot.tree.command(name="hello", description="ให้บอททักทาย")
async def hello(interaction: discord.Interaction):
    await interaction.response.send_message(f"สวัสดี {interaction.user.mention}!")


@bot.tree.command(name="info", description="ดูข้อมูลบอท")
async def info(interaction: discord.Interaction):
    await interaction.response.send_message("บอท Kingvon06 รันบน Render พร้อม Slash Commands")


@bot.tree.command(name="server", description="ดูข้อมูลเซิร์ฟเวอร์")
async def server(interaction: discord.Interaction):
    guild = interaction.guild
    if not guild:
        await interaction.response.send_message("คำสั่งนี้ใช้ได้เฉพาะในเซิร์ฟเวอร์", ephemeral=True)
        return
    await interaction.response.send_message(
        f"เซิร์ฟ: **{guild.name}** | สมาชิก: **{guild.member_count}** | ห้อง: **{len(guild.channels)}**"
    )


@bot.tree.command(name="userinfo", description="ดูข้อมูลผู้ใช้")
@app.commands.describe(member="เลือกสมาชิก (ไม่เลือกจะดูของตัวเอง)")
async def userinfo(interaction: discord.Interaction, member: Optional[discord.Member] = None):
    target = member or interaction.user
    await interaction.response.send_message(
        f"ชื่อ: **{target.display_name}** (`{target.id}`)"
    )


@bot.tree.command(name="roll", description="ทอยลูกเต๋า")
@app.commands.describe(sides="จำนวนหน้าลูกเต๋า (ค่าเริ่มต้น 6)")
async def roll(interaction: discord.Interaction, sides: int = 6):
    sides = max(2, min(sides, 1000))
    result = random.randint(1, sides)
    await interaction.response.send_message(f"🎲 ได้ **{result}** (จาก 1-{sides})")


@bot.tree.command(name="coin", description="โยนเหรียญ หัว/ก้อย")
async def coin(interaction: discord.Interaction):
    result = "หัว" if random.random() < 0.5 else "ก้อย"
    await interaction.response.send_message(f"🪙 ออก **{result}**")


@bot.tree.command(name="choose", description="ให้บอทช่วยเลือก (คั่นด้วยลูกน้ำ ,)")
@app.commands.describe(options="เช่น ข้าวผัด, กะเพรา, ราเมง")
async def choose(interaction: discord.Interaction, options: str):
    items = [x.strip() for x in options.split(",") if x.strip()]
    if len(items) < 2:
        await interaction.response.send_message("ใส่ตัวเลือกอย่างน้อย 2 อย่าง คั่นด้วย ,", ephemeral=True)
        return
    await interaction.response.send_message(f"เลือกให้แล้ว: **{random.choice(items)}**")


@bot.tree.command(name="say", description="ให้บอทพูดตาม")
@app.commands.describe(text="ข้อความที่อยากให้บอทพิมพ์")
async def say(interaction: discord.Interaction, text: str):
    await interaction.response.send_message(text)


@bot.tree.command(name="clear", description="ลบข้อความล่าสุดในห้อง (ต้องมีสิทธิ์ Manage Messages)")
@app.commands.describe(amount="จำนวนข้อความ (1-50)")
@app.commands.default_permissions(manage_messages=True)
async def clear(interaction: discord.Interaction, amount: int = 10):
    if not interaction.channel or not hasattr(interaction.channel, "purge"):
        await interaction.response.send_message("ห้องนี้ลบข้อความไม่ได้", ephemeral=True)
        return
    amount = max(1, min(amount, 50))
    await interaction.response.defer(ephemeral=True)
    deleted = await interaction.channel.purge(limit=amount)
    await interaction.followup.send(f"ลบแล้ว {len(deleted)} ข้อความ", ephemeral=True)


@bot.tree.command(name="kick", description="เตะสมาชิกออกจากเซิร์ฟ")
@app.comma
