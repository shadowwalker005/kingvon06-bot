import discord
from discord import app_commands
from google.colab import userdata

# ดึงโทเคนจากข้อมูลลับ
TOKEN = userdata.get("DISCORD_TOKEN")

if not TOKEN:
    raise RuntimeError("ไม่พบ DISCORD_TOKEN ในข้อมูลลับ")

class Kingvon06(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        synced = await self.tree.sync()
        print(f"ลงทะเบียนคำสั่งแล้ว {len(synced)} คำสั่ง")

bot = Kingvon06()

@bot.event
async def on_ready():
    print(f"Kingvon06 ออนไลน์แล้ว: {bot.user}")

# คำสั่ง ping
@bot.tree.command(name="ping", description="ตรวจสอบสถานะบอต")
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message(
        "Kingvon06 ออนไลน์แล้ว! พร้อมให้บริการ"
    )

# คำสั่ง hello
@bot.tree.command(name="hello", description="ทักทาย Kingvon06")
async def hello(interaction: discord.Interaction):
    await interaction.response.send_message(
        f"สวัสดี {interaction.user.mention}!"
    )

# คำสั่ง info
@bot.tree.command(name="info", description="ดูข้อมูลบอต")
async def info(interaction: discord.Interaction):
    await interaction.response.send_message(
        "Kingvon06 เวอร์ชัน 2.0 กำลังทำงานอยู่!"
    )

# สร้างข้อมูลโปรไฟล์สมาชิก
def create_profile(member: discord.Member):
    embed = discord.Embed(
        title=f"ข้อมูลสมาชิก: {member.display_name}",
        color=discord.Color.blue()
    )
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(name="ชื่อบัญชี", value=str(member), inline=False)
    embed.add_field(name="รหัสสมาชิก", value=str(member.id), inline=False)
    embed.add_field(
        name="วันที่สร้างบัญชี",
        value=discord.utils.format_dt(member.created_at, style="F"),
        inline=False
    )
    if member.joined_at:
        embed.add_field(
            name="วันที่เข้าร่วมเซิร์ฟเวอร์",
            value=discord.utils.format_dt(member.joined_at, style="F"),
            inline=False
        )
    return embed

# คำสั่ง profile
@bot.tree.command(name="profile", description="ดูโปรไฟล์สมาชิก")
@app_commands.describe(member="เลือกสมาชิกที่ต้องการดู")
async def profile(
    interaction: discord.Interaction,
    member: discord.Member = None
):
    target = member or interaction.user
    if not isinstance(target, discord.Member):
        await interaction.response.send_message(
            "ใช้คำสั่งนี้ภายในเซิร์ฟเวอร์นะ",
            ephemeral=True
        )
        return

    await interaction.response.send_message(embed=create_profile(target))

# คำสั่ง userinfo
@bot.tree.command(name="userinfo", description="ดูข้อมูลสมาชิก")
@app_commands.describe(member="เลือกสมาชิกที่ต้องการดู")
async def userinfo(
    interaction: discord.Interaction,
    member: discord.Member = None
):
    target = member or interaction.user
    if not isinstance(target, discord.Member):
        await interaction.response.send_message(
            "ใช้คำสั่งนี้ภายในเซิร์ฟเวอร์นะ",
            ephemeral=True
        )
        return

    await interaction.response.send_message(embed=create_profile(target))

# คำสั่ง clear
@bot.tree.command(name="clear", description="ลบข้อความในห้องแชต")
@app_commands.describe(amount="จำนวนข้อความที่ต้องการลบ ตั้งแต่ 1 ถึง 100")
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
            "บอตยังไม่มีสิทธิ์จัดการข้อความ กรุณาให้สิทธิ์ Manage Messages",
            ephemeral=True
        )
        return

    await interaction.response.defer(ephemeral=True)
    deleted = await interaction.channel.purge(limit=amount)

    await interaction.followup.send(
        f"ลบข้อความเรียบร้อยแล้ว {len(deleted)} ข้อความ",
        ephemeral=True
    )

bot.run(TOKEN)
