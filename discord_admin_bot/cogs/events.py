import discord
from discord.ext import commands
from utils.helpers import create_embed
from database import get_guild_settings, get_mutes, remove_mute
from config import EMBED_COLOR_INFO

class Events(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.bot.loop.create_task(self.check_mutes())

    async def check_mutes(self):
        '''التحقق من انتهاء مدة الكتم عند بدء التشغيل'''
        await self.bot.wait_until_ready()
        mutes = get_mutes()
        for guild_id, members in mutes.items():
            guild = self.bot.get_guild(int(guild_id))
            if not guild:
                continue
            mute_role = discord.utils.get(guild.roles, name="Muted")
            if not mute_role:
                continue
            for member_id, until in members.items():
                if until <= discord.utils.utcnow().timestamp():
                    # انتهت المدة
                    member = guild.get_member(int(member_id))
                    if member and mute_role in member.roles:
                        try:
                            await member.remove_roles(mute_role, reason="انتهت مدة الكتم")
                        except:
                            pass
                    remove_mute(guild_id, member_id)

    @commands.Cog.listener()
    async def on_ready(self):
        print(f"✅ البوت جاهز: {self.bot.user}")

    @commands.Cog.listener()
    async def on_member_join(self, member):
        '''عند انضمام عضو جديد - إرسال ترحيب إذا تم تفعيله'''
        settings = get_guild_settings(member.guild.id)
        if welcome_channel_id := settings.get("welcome_channel"):
            channel = member.guild.get_channel(welcome_channel_id)
            if channel:
                embed = create_embed("👋 مرحباً!", f"أهلاً بك {member.mention} في سيرفر **{member.guild.name}**!", EMBED_COLOR_INFO)
                await channel.send(embed=embed)

        # إذا كان العضو مكتوماً مسبقاً (عند الخروج والعودة)
        mutes = get_mutes()
        if str(member.guild.id) in mutes and str(member.id) in mutes[str(member.guild.id)]:
            mute_role = discord.utils.get(member.guild.roles, name="Muted")
            if mute_role:
                await member.add_roles(mute_role, reason="إعادة تطبيق الكتم بعد العودة")

    @commands.Cog.listener()
    async def on_member_remove(self, member):
        '''عند مغادرة عضو - تسجيل في السجلات'''
        await self.log_event(member.guild, "👋 مغادرة", f"{member.mention} ({member}) غادر السيرفر.")

    @commands.Cog.listener()
    async def on_message_delete(self, message):
        '''عند حذف رسالة - تسجيل في السجلات'''
        if message.author.bot:
            return
        await self.log_event(message.guild, "🗑️ حذف رسالة", f"**العضو:** {message.author.mention}\n**القناة:** {message.channel.mention}\n**المحتوى:** {message.content}", color=0xffa500)

    @commands.Cog.listener()
    async def on_message_edit(self, before, after):
        '''عند تعديل رسالة - تسجيل في السجلات'''
        if before.author.bot or before.content == after.content:
            return
        await self.log_event(before.guild, "✏️ تعديل رسالة", f"**العضو:** {before.author.mention}\n**القناة:** {before.channel.mention}\n**قبل:** {before.content}\n**بعد:** {after.content}", color=0xffa500)

    async def log_event(self, guild, title, description, color=EMBED_COLOR_INFO):
        '''تسجيل الأحداث في قناة السجلات'''
        if not guild:
            return
        settings = get_guild_settings(guild.id)
        log_channel_id = settings.get("log_channel")
        if not log_channel_id:
            return
        channel = guild.get_channel(log_channel_id)
        if not channel:
            return
        embed = create_embed(f"📋 حدث | {title}", description, color)
        try:
            await channel.send(embed=embed)
        except:
            pass

async def setup(bot):
    await bot.add_cog(Events(bot))
