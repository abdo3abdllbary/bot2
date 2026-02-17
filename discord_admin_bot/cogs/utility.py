import discord
from discord.ext import commands
from discord import app_commands
from utils.helpers import create_embed
from config import EMBED_COLOR_INFO

class Utility(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="ping", description="اختبار سرعة البوت")
    async def ping(self, interaction: discord.Interaction):
        latency = round(self.bot.latency * 1000)
        embed = create_embed("🏓 بونغ!", f"زمن الاستجابة: **{latency}ms**", EMBED_COLOR_INFO)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="serverinfo", description="معلومات عن السيرفر")
    async def serverinfo(self, interaction: discord.Interaction):
        guild = interaction.guild
        embed = discord.Embed(title=guild.name, description=guild.description, color=EMBED_COLOR_INFO)
        embed.set_thumbnail(url=guild.icon.url if guild.icon else None)
        embed.add_field(name="🆔 الآيدي", value=guild.id, inline=True)
        embed.add_field(name="👑 المالك", value=guild.owner.mention, inline=True)
        embed.add_field(name="📆 تاريخ الإنشاء", value=guild.created_at.strftime("%Y-%m-%d"), inline=True)
        embed.add_field(name="👥 الأعضاء", value=guild.member_count, inline=True)
        embed.add_field(name="💬 القنوات النصية", value=len(guild.text_channels), inline=True)
        embed.add_field(name="🔊 القنوات الصوتية", value=len(guild.voice_channels), inline=True)
        embed.add_field(name="📚 الرتب", value=len(guild.roles), inline=True)
        embed.add_field(name="😃 الإيموجي", value=len(guild.emojis), inline=True)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="userinfo", description="معلومات عن عضو")
    @app_commands.describe(member="العضو (اختياري)")
    async def userinfo(self, interaction: discord.Interaction, member: discord.Member = None):
        if member is None:
            member = interaction.user
        embed = discord.Embed(title=f"معلومات {member.display_name}", color=member.color)
        embed.set_thumbnail(url=member.display_avatar.url)
        embed.add_field(name="🆔 الآيدي", value=member.id, inline=True)
        embed.add_field(name="📛 الاسم", value=member.name, inline=True)
        embed.add_field(name="📆 تاريخ الانضمام للسيرفر", value=member.joined_at.strftime("%Y-%m-%d"), inline=True)
        embed.add_field(name="📆 تاريخ إنشاء الحساب", value=member.created_at.strftime("%Y-%m-%d"), inline=True)
        roles = [r.mention for r in member.roles[1:]]  # تخطي @everyone
        embed.add_field(name=f"📚 الرتب ({len(roles)})", value=" ".join(roles) if roles else "لا يوجد", inline=False)
        embed.set_footer(text=f"طلب بواسطة {interaction.user.name}")
        await interaction.response.send_message(embed=embed)

async def setup(bot):
    await bot.add_cog(Utility(bot))
