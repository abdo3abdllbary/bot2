from discord.ext import commands
import discord

def is_admin():
    async def predicate(ctx):
        if ctx.author.guild_permissions.administrator:
            return True
        await ctx.respond("❌ لا تمتلك صلاحية **Administrator**.", ephemeral=True)
        return False
    return commands.check(predicate)

def has_permissions(**perms):
    async def predicate(ctx):
        missing = [perm for perm in perms if not getattr(ctx.author.guild_permissions, perm, False)]
        if not missing:
            return True
        missing_fmt = ', '.join(missing).replace('_', ' ').title()
        await ctx.respond(f"❌ أنت تفتقر إلى الصلاحيات: {missing_fmt}", ephemeral=True)
        return False
    return commands.check(predicate)

def can_act(target, author, bot):
    if target.top_role >= author.top_role:
        return False, "لا يمكنك التفاعل مع عضو له رتبة أعلى أو مساوية."
    if target.top_role >= bot.top_role:
        return False, "لا يمكن للبوت التفاعل مع عضو له رتبة أعلى."
    return True, ""
