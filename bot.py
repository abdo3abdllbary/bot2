import discord
from discord.ext import commands
from discord import app_commands
import datetime
import asyncio

# 1. إعداد الصلاحيات
intents = discord.Intents.all()

class AdminBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix='!', intents=intents, help_command=None)

    async def setup_hook(self):
        print("--- يتم الآن تجهيز أوامر السلاش ---")

bot = AdminBot()

@bot.event
async def on_ready():
    print(f'===================================')
    print(f'تم تسجيل الدخول بنجاح كـ: {bot.user.name}')
    print(f'الحالة: الأوامر جاهزة للاستخدام الآن عبر /')
    print(f'===================================')
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name="إدارة السيرفر | /"))

# --- أمر المزامنة (للاحتياط) ---
@bot.command()
@commands.is_owner()
async def sync(ctx):
    try:
        synced = await bot.tree.sync()
        await ctx.send(f"✅ تم تحديث {len(synced)} أمر سلاش!")
    except Exception as e:
        await ctx.send(f"❌ خطأ: {e}")

# ==========================================
# قائمة الأوامر الإدارية (Slash Commands)
# ==========================================

# 1. البنق /ping
@bot.tree.command(name="ping", description="قياس سرعة استجابة البوت")
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message(f"🏓 Pong! `{round(bot.latency * 1000)}ms`", ephemeral=True)

# 2. الحظر /ban
@bot.tree.command(name="ban", description="حظر عضو من السيرفر")
@app_commands.describe(member="العضو", reason="السبب")
@app_commands.default_permissions(ban_members=True)
async def ban(interaction: discord.Interaction, member: discord.Member, reason: str = "غير محدد"):
    try:
        await member.ban(reason=reason)
        await interaction.response.send_message(f"🔨 تم حظر {member.mention} بنجاح.")
    except Exception as e:
        # هنا سيظهر الخطأ الحقيقي من ديسكورد
        await interaction.response.send_message(f"❌ فشل الحظر. السبب: `{e}`\n(تأكد أن رتبة البوت أعلى من رتبة العضو وأنه يملك صلاحيات)", ephemeral=True)

# 3. الطرد /kick
@bot.tree.command(name="kick", description="طرد عضو من السيرفر")
@app_commands.default_permissions(kick_members=True)
async def kick(interaction: discord.Interaction, member: discord.Member, reason: str = "غير محدد"):
    try:
        await member.kick(reason=reason)
        await interaction.response.send_message(f"🚫 تم طرد {member.mention} بنجاح.")
    except Exception as e:
        await interaction.response.send_message(f"❌ فشل الطرد. السبب: `{e}`", ephemeral=True)

# 4. مسح الرسائل /clear
@bot.tree.command(name="clear", description="مسح عدد من الرسائل")
@app_commands.default_permissions(manage_messages=True)
async def clear(interaction: discord.Interaction, amount: int):
    await interaction.response.defer(ephemeral=True)
    try:
        deleted = await interaction.channel.purge(limit=amount)
        await interaction.followup.send(f"✅ تم مسح {len(deleted)} رسالة.")
    except Exception as e:
         await interaction.followup.send(f"❌ فشل المسح. السبب: `{e}`")

# 5. القفل /lock
@bot.tree.command(name="lock", description="قفل القناة")
@app_commands.default_permissions(manage_channels=True)
async def lock(interaction: discord.Interaction):
    try:
        await interaction.channel.set_permissions(interaction.guild.default_role, send_messages=False)
        await interaction.response.send_message("🔒 تم قفل القناة بنجاح.")
    except Exception as e:
        await interaction.response.send_message(f"❌ فشل القفل. السبب: `{e}`", ephemeral=True)

# 6. الفتح /unlock
@bot.tree.command(name="unlock", description="فتح القناة")
@app_commands.default_permissions(manage_channels=True)
async def unlock(interaction: discord.Interaction):
    try:
        await interaction.channel.set_permissions(interaction.guild.default_role, send_messages=True)
        await interaction.response.send_message("🔓 تم فتح القناة.")
    except Exception as e:
        await interaction.response.send_message(f"❌ فشل الفتح. السبب: `{e}`", ephemeral=True)

# 7. الميوت /timeout
@bot.tree.command(name="timeout", description="إسكات عضو (بالدقائق)")
@app_commands.default_permissions(moderate_members=True)
async def timeout(interaction: discord.Interaction, member: discord.Member, minutes: int):
    try:
        duration = datetime.timedelta(minutes=minutes)
        await member.timeout(duration)
        await interaction.response.send_message(f"🤐 تم إسكات {member.mention} لمدة {minutes} دقيقة.")
    except Exception as e:
        await interaction.response.send_message(f"❌ فشل الإسكات. السبب: `{e}`", ephemeral=True)

# 8. فك الميوت /untimeout
@bot.tree.command(name="untimeout", description="فك الإسكات عن عضو")
@app_commands.default_permissions(moderate_members=True)
async def untimeout(interaction: discord.Interaction, member: discord.Member):
    try:
        await member.timeout(None)
        await interaction.response.send_message(f"🔊 تم فك الإسكات عن {member.mention}.")
    except Exception as e:
        await interaction.response.send_message(f"❌ فشل فك الإسكات. السبب: `{e}`", ephemeral=True)

# --- تشغيل البوت مع التوكن ---
TOKEN = 'MTQ3MjY2MTEyNTI0NTA0NjgwNA.G77_0y.gEj8qxC5Ce7RlTGcvXppOR9XmuZTpX2_RU7uC0'

async def main():
    async with bot:
        await bot.start(TOKEN)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
