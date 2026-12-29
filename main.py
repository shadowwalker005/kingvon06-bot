import os
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands
from aiohttp import web


# อ่านโทเคนจาก Environment Variables ของ Render
TOKEN = os.getenv("DISCORD_TOKEN")

if not TOKEN:
    raise RuntimeError("ไม่พบ DISCORD_TOKEN กรุณาตั้งค่าใน Render")

intents = discord.Intents.default()


class Kingvon06(commands.Bot):

    async def setup_hook(self):
        # เปิดหน้าเว็บให้ Render ตรวจสอบบริการ
        app = web.Application()

        async def home(request):
            return web.Response(text="Kingvon06 is running!")

        app.router.add_get("/", home)

        runner = web.AppRunner(app)
        await runner.setup()

        port = int(os.getenv("PORT", "10000"))
        site = web.TCPSite(runner, "0.0.0.0", port)
        await site.start()

        print(f"เว็บพร้อมทำงานที่พอร์ต {port}")

        # ลงทะเบียนคำสั่งกับ Discord
        synced = await self.tree.sync()
        print(f"ลงทะเบียนคำสั่งแล้ว {len(synced)} คำสั่ง")


bot = Kingvon06(
    command_prefix="!",
    intents=intents
)


@bot.event
async def on_ready():
    print(f"Kingvon06 ออนไลน์แล้ว: {bot.user}")


# คำสั่ง ping
@bot.tree.command(
    name="ping",
    description="ตรวจสอบสถานะบอต"
)
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message(
        "Kingvon06 ออนไลน์แล้ว! พร้อมให้บริการ"
    )


# คำสั่ง hello
@bot.tree.command(
    name="hello",
    description="ให้บอตทักทาย"
)
async def hello(interaction: discord.Interaction):
    await interaction.response.send_message(
        f"สวัสดี {interaction.user.mention}!"
    )


# คำสั่ง info
@bot.tree.command(
    name="info",
    description="ดูข้อมูลบอต"
)
async def info(interaction: discord.Interaction):
    embed = discord.Embed(
        title="Kingvon06",
        description="บอตประจำเซิร์ฟเวอร์ THOUSAND WINTERS #7777",
        color=discord.Color.blue()
    )

    embed.add_field(
        name="สถานะ",
        value="กำลังทำงาน",
        inline=True
    )

    embed.add_field(
        name="เวอร์ชัน",
        value="1.0",
        inline=True
    )

    await interaction.response.send_message(embed=embed)


# คำสั่ง userinfo
@bot.tree.command(
    name="userinfo",
    description="ดูข้อมูลสมาชิก"
)
@app_commands.describe(member="เลือกสมาชิกที่ต้องการดู")
async def userinfo(
    interaction: discord.Interaction,
    member: Optional[discord.Member] = None
):
    member = member or interaction.user

    embed = discord.Embed(
        title=f"ข้อมูลสมาชิก: {member.display_name}",
        color=discord.Color.blue()
    )

    embed.set_thumbnail(url=member.display_avatar.url)

    embed.add_field(
        name="ชื่อผู้ใช้",
        value=str(member),
        inline=True
    )

    embed.add_field(
        name="รหัสสมาชิก",
        value=str(member.id),
        inline=True
    )

    embed.add_field(
        name="วันที่เข้าร่วมเซิร์ฟเวอร์",
        value=discord.utils.format_dt(member.joined_at, style="D")
        if member.joined_at else "ไม่ทราบ",
        inline=False
    )

    await interaction.response.send_message(embed=embed)


# คำสั่ง profile
@bot.tree.command(
    name="profile",
    description="ดูโปรไฟล์สมาชิก"
)
@app_commands.describe(member="เลือกสมาชิกที่ต้องการดู")
async def profile(
    interaction: discord.Interaction,
    member: Optional[discord.Member] = None
):
    member = member or interaction.user

    embed = discord.Embed(
        title=f"โปรไฟล์ของ {member.display_name}",
        color=discord.Color.purple()
    )

    embed.set_image(url=member.display_avatar.url)

    embed.add_field(
        name="ชื่อบัญชี",
        value=str(member),
        inline=True
    )

    embed.add_field(
        name="สถานะในเซิร์ฟเวอร์",
        value="สมาชิก",
        inline=True
    )

    await interaction.response.send_message(embed=embed)


# คำสั่ง clear
@bot.tree.command(
    name="clear",
    description="ลบข้อความในห้องแชต"
)
@app_commands.describe(
    amount="จำนวนข้อความที่ต้องการลบ ตั้งแต่ 1 ถึง 100"
)
async def clear(
    interaction: discord.Interaction,
    amount: app_commands.Range[int, 1, 100]
):
    if not interaction.user.guild_permissions.manage_messages:
        await interaction.response.send_message(
            "มึงไม่มีสิทธิ์จัดการข้อความในห้องนี้",
            ephemeral=True
        )
        return

    if not interaction.app_permissions.manage_messages:
        await interaction.response.send_message(
            "บอตยังไม่มีสิทธิ์ Manage Messages",
            ephemeral=True
        )
        return

    if not isinstance(interaction.channel, discord.TextChannel):
        await interaction.response.send_message(
            "คำสั่งนี้ใช้ได้เฉพาะห้องข้อความ",
            ephemeral=True
        )
        return

    await interaction.response.defer(ephemeral=True)

    deleted = await interaction.channel.purge(limit=amount)

    await interaction.followup.send(
        f"ลบข้อความเรียบร้อยแล้ว {len(deleted)} ข้อความ",
        ephemeral=True
 
