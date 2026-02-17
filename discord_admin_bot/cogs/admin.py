# cogs/admin.py
import discord
from discord.ext import commands
from discord import app_commands
from utils.checks import is_admin
from utils.helpers import create_embed
from database import get_guild_settings, update_guild_settings
from config import EMBED_COLOR_SUCCESS, EMBED_COLOR_INFO

class Admin(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="setlog", description="تعيين قناة السجلات")
    @app_commands.describe(channel="القناة التي ستُرسل فيها السجلات")
    @is_admin()
    async def setlog(self, interaction: discord.Interaction, channel: discord.TextChannel):
        update_guild_settings(interaction.guild.id, log_channel=channel.id)
        embed = create_embed("تم التحديث", f"تم تعيين قناة السجلات إلى {channel.mention}", EMBED_COLOR_SUCCESS)
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="settings", description="عرض إعدادات البوت في السيرفر")
    @is_admin()
    async def settings(self, interaction: discord.Interaction):
        settings = get_guild_settings(interaction.guild.id)
        log_channel = interaction.guild.get_channel(settings.get("log_channel", 0))
        log_channel_mention = log_channel.mention if log_channel else "غير معين"

        embed = create_embed("إعدادات السيرفر", f"**قناة السجلات:** {log_channel_mention}", EMBED_COLOR_INFO)
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="slowmode", description="تعيين وضع البطء في القناة")
    @app_commands.describe(seconds="عدد الثواني بين الرسائل (0 لتعطيل)")
    @is_admin()
    async def slowmode(self, interaction: discord.Interaction, seconds: int):
        try:
            await interaction.channel.edit(slowmode_delay=seconds)
            if seconds > 0:
                embed = create_embed("تم التفعيل", f"تم تعيين وضع البطء إلى {seconds} ثانية في {interaction.channel.mention}", EMBED_COLOR_SUCCESS)
            else:
                embed = create_embed("تم التعطيل", f"تم تعطيل وضع البطء في {interaction.channel.mention}", EMBED_COLOR_SUCCESS)
            await interaction.response.send_message(embed=embed)
        except Exception as e:
            embed = create_embed("خطأ", f"حدث خطأ: {str(e)}", 0xff0000)
            await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="lock", description="قفل القناة (منع الكتابة للكل)")
    @is_admin()
    async def lock(self, interaction: discord.Interaction):
        # استخدام defer لأن العملية قد تستغرق وقتاً
        await interaction.response.defer(ephemeral=True)

        try:
            # منع الدور @everyone من الإرسال
            overwrite = interaction.channel.overwrites_for(interaction.guild.default_role)
            overwrite.send_messages = False
            await interaction.channel.set_permissions(interaction.guild.default_role, overwrite=overwrite)

            embed = create_embed("🔒 تم القفل", f"تم قفل القناة {interaction.channel.mention}", EMBED_COLOR_SUCCESS)
            await interaction.followup.send(embed=embed)
        except Exception as e:
            embed = create_embed("خطأ", f"حدث خطأ: {str(e)}", 0xff0000)
            await interaction.followup.send(embed=embed, ephemeral=True)

    @app_commands.command(name="unlock", description="فتح القناة (السماح بالكتابة للكل)")
    @is_admin()
    async def unlock(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)

        try:
            overwrite = interaction.channel.overwrites_for(interaction.guild.default_role)
            overwrite.send_messages = None  # إعادة للإعدادات الافتراضية
            await interaction.channel.set_permissions(interaction.guild.default_role, overwrite=overwrite)

            embed = create_embed("🔓 تم الفتح", f"تم فتح القناة {interaction.channel.mention}", EMBED_COLOR_SUCCESS)
            await interaction.followup.send(embed=embed)
        except Exception as e:
            embed = create_embed("خطأ", f"حدث خطأ: {str(e)}", 0xff0000)
            await interaction.followup.send(embed=embed, ephemeral=True)

    @app_commands.command(name="setnick", description="تغيير اسم العضو")
    @app_commands.describe(member="العضو", nickname="الاسم الجديد")
    @is_admin()
    async def setnick(self, interaction: discord.Interaction, member: discord.Member, nickname: str = None):
        try:
            old_nick = member.display_name
            await member.edit(nick=nickname, reason=f"بواسطة {interaction.user}")
            if nickname:
                embed = create_embed("تم التغيير", f"تم تغيير اسم {member.mention} من `{old_nick}` إلى `{nickname}`", EMBED_COLOR_SUCCESS)
            else:
                embed = create_embed("تم التغيير", f"تم إعادة تعيين اسم {member.mention} إلى اسمه الأصلي.", EMBED_COLOR_SUCCESS)
            await interaction.response.send_message(embed=embed)
        except Exception as e:
            embed = create_embed("خطأ", f"حدث خطأ: {str(e)}", 0xff0000)
            await interaction.response.send_message(embed=embed, ephemeral=True)

# ⚠️ هذه الدالة مهمة جداً لتحميل الـ cog
async def setup(bot):
    await bot.add_cog(Admin(bot))
