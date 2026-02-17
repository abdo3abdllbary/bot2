import discord
from discord.ext import commands
from discord import app_commands
from utils.checks import is_admin, has_permissions, can_act
from utils.helpers import create_embed, parse_time, format_timedelta
from database import add_warning, get_warnings, remove_warning, add_mute, remove_mute, get_guild_settings
from datetime import datetime, timedelta
import asyncio
from config import EMBED_COLOR_SUCCESS, EMBED_COLOR_ERROR, EMBED_COLOR_WARNING

class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.mute_role_cache = {}

    async def get_mute_role(self, guild):
        '''الحصول على رتبة الكتم أو إنشاؤها'''
        if guild.id in self.mute_role_cache:
            role = guild.get_role(self.mute_role_cache[guild.id])
            if role:
                return role

        # البحث عن رتبة موجودة باسم Muted
        role = discord.utils.get(guild.roles, name="Muted")
        if not role:
            # إنشاء رتبة جديدة
            role = await guild.create_role(name="Muted", reason="رتبة الكتم للبوت")
            # منع الرتبة من إرسال الرسائل في جميع القنوات
            for channel in guild.channels:
                await channel.set_permissions(role, send_messages=False, add_reactions=False)
        self.mute_role_cache[guild.id] = role.id
        return role

    @app_commands.command(name="clear", description="مسح عدد معين من الرسائل")
    @app_commands.describe(amount="عدد الرسائل المراد مسحها (1-100)")
    @has_permissions(manage_messages=True)
    async def clear(self, interaction: discord.Interaction, amount: int):
        await interaction.response.defer(ephemeral=True)
        if amount < 1 or amount > 100:
            embed = create_embed("خطأ", "الرجاء إدخال رقم بين 1 و 100", EMBED_COLOR_ERROR)
            return await interaction.followup.send(embed=embed, ephemeral=True)

        deleted = await interaction.channel.purge(limit=amount)
        embed = create_embed("تم المسح", f"تم حذف {len(deleted)} رسالة.", EMBED_COLOR_SUCCESS)
        await interaction.followup.send(embed=embed, ephemeral=True)

        # تسجيل العملية في قناة السجلات إذا وجدت
        await self.log_action(interaction.guild, "🧹 مسح رسائل", f"تم مسح {len(deleted)} رسالة بواسطة {interaction.user.mention} في {interaction.channel.mention}")

    @app_commands.command(name="kick", description="طرد عضو من السيرفر")
    @app_commands.describe(member="العضو المراد طرده", reason="سبب الطرد (اختياري)")
    @has_permissions(kick_members=True)
    async def kick(self, interaction: discord.Interaction, member: discord.Member, reason: str = "لم يتم تحديد سبب"):
        await interaction.response.defer(ephemeral=True)

        can, msg = can_act(member, interaction.user, interaction.guild.me)
        if not can:
            embed = create_embed("خطأ", msg, EMBED_COLOR_ERROR)
            return await interaction.followup.send(embed=embed, ephemeral=True)

        try:
            await member.kick(reason=f"{interaction.user}: {reason}")
            embed = create_embed("تم الطرد", f"تم طرد {member.mention}\n**السبب:** {reason}", EMBED_COLOR_SUCCESS)
            await interaction.followup.send(embed=embed, ephemeral=True)
            await self.log_action(interaction.guild, "👢 طرد", f"تم طرد {member.mention} بواسطة {interaction.user.mention}\nالسبب: {reason}")
        except Exception as e:
            embed = create_embed("خطأ", f"حدث خطأ أثناء الطرد: {str(e)}", EMBED_COLOR_ERROR)
            await interaction.followup.send(embed=embed, ephemeral=True)

    @app_commands.command(name="ban", description="حظر عضو من السيرفر")
    @app_commands.describe(member="العضو المراد حظره", delete_message_days="حذف رسائل العضو (0-7)", reason="سبب الحظر")
    @has_permissions(ban_members=True)
    async def ban(self, interaction: discord.Interaction, member: discord.User, delete_message_days: int = 0, reason: str = "لم يتم تحديد سبب"):
        await interaction.response.defer(ephemeral=True)

        # إذا كان العضو موجوداً في السيرفر، نتحقق من الرتب
        if isinstance(member, discord.Member):
            can, msg = can_act(member, interaction.user, interaction.guild.me)
            if not can:
                embed = create_embed("خطأ", msg, EMBED_COLOR_ERROR)
                return await interaction.followup.send(embed=embed, ephemeral=True)

        try:
            await interaction.guild.ban(member, reason=f"{interaction.user}: {reason}", delete_message_days=delete_message_days)
            embed = create_embed("تم الحظر", f"تم حظر {member.mention}\n**السبب:** {reason}\n**حذف الرسائل:** {delete_message_days} يوم", EMBED_COLOR_SUCCESS)
            await interaction.followup.send(embed=embed, ephemeral=True)
            await self.log_action(interaction.guild, "🔨 حظر", f"تم حظر {member.mention} بواسطة {interaction.user.mention}\nالسبب: {reason}\nحذف الرسائل: {delete_message_days}")
        except Exception as e:
            embed = create_embed("خطأ", f"حدث خطأ أثناء الحظر: {str(e)}", EMBED_COLOR_ERROR)
            await interaction.followup.send(embed=embed, ephemeral=True)

    @app_commands.command(name="unban", description="إلغاء حظر عضو")
    @app_commands.describe(user_id="آيدي العضو المراد إلغاء حظره", reason="سبب إلغاء الحظر")
    @has_permissions(ban_members=True)
    async def unban(self, interaction: discord.Interaction, user_id: str, reason: str = "لم يتم تحديد سبب"):
        await interaction.response.defer(ephemeral=True)

        try:
            user = await self.bot.fetch_user(int(user_id))
            await interaction.guild.unban(user, reason=f"{interaction.user}: {reason}")
            embed = create_embed("تم إلغاء الحظر", f"تم إلغاء حظر {user.mention}\n**السبب:** {reason}", EMBED_COLOR_SUCCESS)
            await interaction.followup.send(embed=embed, ephemeral=True)
            await self.log_action(interaction.guild, "🔓 إلغاء حظر", f"تم إلغاء حظر {user.mention} بواسطة {interaction.user.mention}\nالسبب: {reason}")
        except discord.NotFound:
            embed = create_embed("خطأ", "لم يتم العثور على عضو بهذا الآيدي أو أنه غير محظور.", EMBED_COLOR_ERROR)
            await interaction.followup.send(embed=embed, ephemeral=True)
        except Exception as e:
            embed = create_embed("خطأ", f"حدث خطأ: {str(e)}", EMBED_COLOR_ERROR)
            await interaction.followup.send(embed=embed, ephemeral=True)

    @app_commands.command(name="mute", description="كتم صوت عضو (منع الكتابة)")
    @app_commands.describe(member="العضو المراد كتمه", duration="المدة مثلاً: 10m, 1h, 2d", reason="سبب الكتم")
    @has_permissions(manage_roles=True)
    async def mute(self, interaction: discord.Interaction, member: discord.Member, duration: str, reason: str = "لم يتم تحديد سبب"):
        await interaction.response.defer(ephemeral=True)

        can, msg = can_act(member, interaction.user, interaction.guild.me)
        if not can:
            embed = create_embed("خطأ", msg, EMBED_COLOR_ERROR)
            return await interaction.followup.send(embed=embed, ephemeral=True)

        # تحليل المدة
        delta = parse_time(duration)
        if not delta:
            embed = create_embed("خطأ", "صيغة المدة غير صحيحة. استخدم مثلاً: 10s, 5m, 2h, 1d", EMBED_COLOR_ERROR)
            return await interaction.followup.send(embed=embed, ephemeral=True)

        mute_role = await self.get_mute_role(interaction.guild)
        if mute_role in member.roles:
            embed = create_embed("خطأ", f"{member.mention} مكتوم بالفعل.", EMBED_COLOR_WARNING)
            return await interaction.followup.send(embed=embed, ephemeral=True)

        try:
            await member.add_roles(mute_role, reason=f"{interaction.user}: {reason}")
            until = datetime.utcnow() + delta
            add_mute(interaction.guild.id, member.id, until.timestamp())

            # جدولة إلغاء الكتم
            self.bot.loop.create_task(self.auto_unmute(interaction.guild.id, member.id, until))

            embed = create_embed("تم الكتم", f"تم كتم {member.mention}\n**المدة:** {format_timedelta(delta)}\n**السبب:** {reason}", EMBED_COLOR_SUCCESS)
            await interaction.followup.send(embed=embed, ephemeral=True)
            await self.log_action(interaction.guild, "🔇 كتم", f"تم كتم {member.mention} بواسطة {interaction.user.mention}\nالمدة: {format_timedelta(delta)}\nالسبب: {reason}")
        except Exception as e:
            embed = create_embed("خطأ", f"حدث خطأ: {str(e)}", EMBED_COLOR_ERROR)
            await interaction.followup.send(embed=embed, ephemeral=True)

    async def auto_unmute(self, guild_id, member_id, until):
        '''إلغاء الكتم تلقائياً بعد انتهاء المدة'''
        await discord.utils.sleep_until(until)
        guild = self.bot.get_guild(guild_id)
        if not guild:
            return
        member = guild.get_member(member_id)
        if not member:
            remove_mute(guild_id, member_id)
            return

        mute_role = await self.get_mute_role(guild)
        if mute_role in member.roles:
            try:
                await member.remove_roles(mute_role, reason="انتهت مدة الكتم")
                remove_mute(guild_id, member_id)
                # إرسال رسالة خاصة للعضو
                try:
                    embed = create_embed("تم إلغاء كتمك", f"انتهت مدة الكتم في {guild.name}.", EMBED_COLOR_INFO)
                    await member.send(embed=embed)
                except:
                    pass
            except:
                pass

    @app_commands.command(name="unmute", description="إلغاء كتم عضو")
    @app_commands.describe(member="العضو المراد إلغاء كتمه", reason="سبب إلغاء الكتم")
    @has_permissions(manage_roles=True)
    async def unmute(self, interaction: discord.Interaction, member: discord.Member, reason: str = "لم يتم تحديد سبب"):
        await interaction.response.defer(ephemeral=True)

        mute_role = await self.get_mute_role(interaction.guild)
        if mute_role not in member.roles:
            embed = create_embed("خطأ", f"{member.mention} ليس مكتوماً.", EMBED_COLOR_WARNING)
            return await interaction.followup.send(embed=embed, ephemeral=True)

        try:
            await member.remove_roles(mute_role, reason=f"{interaction.user}: {reason}")
            remove_mute(interaction.guild.id, member.id)
            embed = create_embed("تم إلغاء الكتم", f"تم إلغاء كتم {member.mention}\n**السبب:** {reason}", EMBED_COLOR_SUCCESS)
            await interaction.followup.send(embed=embed, ephemeral=True)
            await self.log_action(interaction.guild, "🔊 إلغاء كتم", f"تم إلغاء كتم {member.mention} بواسطة {interaction.user.mention}\nالسبب: {reason}")
        except Exception as e:
            embed = create_embed("خطأ", f"حدث خطأ: {str(e)}", EMBED_COLOR_ERROR)
            await interaction.followup.send(embed=embed, ephemeral=True)

    @app_commands.command(name="warn", description="إعطاء تحذير لعضو")
    @app_commands.describe(member="العضو", reason="سبب التحذير")
    @has_permissions(manage_messages=True)
    async def warn(self, interaction: discord.Interaction, member: discord.Member, reason: str):
        await interaction.response.defer(ephemeral=True)

        warn_id = add_warning(interaction.guild.id, member.id, interaction.user.id, reason)
        embed = create_embed("تم التحذير", f"تم تحذير {member.mention}\n**السبب:** {reason}\n**رقم التحذير:** {warn_id}", EMBED_COLOR_WARNING)
        await interaction.followup.send(embed=embed, ephemeral=True)

        # إرسال رسالة خاصة للعضو
        try:
            dm_embed = create_embed(f"تحذير من {interaction.guild.name}", f"**السبب:** {reason}\n**بواسطة:** {interaction.user.name}", EMBED_COLOR_WARNING)
            await member.send(embed=dm_embed)
        except:
            pass

        await self.log_action(interaction.guild, "⚠️ تحذير", f"تم تحذير {member.mention} بواسطة {interaction.user.mention}\nالسبب: {reason} (رقم {warn_id})")

    @app_commands.command(name="warnings", description="عرض تحذيرات عضو")
    @app_commands.describe(member="العضو")
    async def warnings(self, interaction: discord.Interaction, member: discord.Member):
        await interaction.response.defer(ephemeral=True)

        warns = get_warnings(interaction.guild.id, member.id)
        if not warns:
            embed = create_embed("التحذيرات", f"{member.mention} ليس لديه أي تحذيرات.", EMBED_COLOR_INFO)
            return await interaction.followup.send(embed=embed, ephemeral=True)

        desc = ""
        for w in warns:
            mod = interaction.guild.get_member(w['mod_id'])
            mod_name = mod.mention if mod else f"<@{w['mod_id']}>"
            desc += f"**#{w['id']}** - {w['reason']} - بواسطة {mod_name} - {w['timestamp'][:10]}\n"

        embed = create_embed(f"تحذيرات {member.display_name}", desc, EMBED_COLOR_INFO)
        await interaction.followup.send(embed=embed, ephemeral=True)

    @app_commands.command(name="delwarn", description="حذف تحذير معين")
    @app_commands.describe(member="العضو", warn_id="رقم التحذير")
    @has_permissions(manage_messages=True)
    async def delwarn(self, interaction: discord.Interaction, member: discord.Member, warn_id: int):
        await interaction.response.defer(ephemeral=True)

        if remove_warning(interaction.guild.id, member.id, warn_id):
            embed = create_embed("تم الحذف", f"تم حذف التحذير رقم {warn_id} للعضو {member.mention}.", EMBED_COLOR_SUCCESS)
            await interaction.followup.send(embed=embed, ephemeral=True)
            await self.log_action(interaction.guild, "🗑️ حذف تحذير", f"تم حذف التحذير رقم {warn_id} للعضو {member.mention} بواسطة {interaction.user.mention}")
        else:
            embed = create_embed("خطأ", f"لم يتم العثور على تحذير رقم {warn_id} للعضو {member.mention}.", EMBED_COLOR_ERROR)
            await interaction.followup.send(embed=embed, ephemeral=True)

    async def log_action(self, guild, action, description):
        '''تسجيل الإجراءات في قناة السجلات المحددة'''
        settings = get_guild_settings(guild.id)
        log_channel_id = settings.get("log_channel")
        if not log_channel_id:
            return
        channel = guild.get_channel(log_channel_id)
        if not channel:
            return
        embed = create_embed(f"📋 سجل | {action}", description, EMBED_COLOR_INFO)
        try:
            await channel.send(embed=embed)
        except:
            pass

async def setup(bot):
    await bot.add_cog(Moderation(bot))
