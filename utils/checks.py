"""
Decoradores personalizados para verificación de permisos.
"""

from discord.ext import commands
import discord


def is_mod():
    """Verifica si el usuario tiene permisos de moderador."""
    async def predicate(ctx):
        if ctx.author.guild_permissions.kick_members or \
           ctx.author.guild_permissions.ban_members or \
           ctx.author.guild_permissions.manage_messages:
            return True
        raise commands.MissingPermissions(["kick_members o ban_members o manage_messages"])
    return commands.check(predicate)


def is_admin():
    """Verifica si el usuario tiene permisos de administrador."""
    async def predicate(ctx):
        if ctx.author.guild_permissions.administrator:
            return True
        raise commands.MissingPermissions(["administrator"])
    return commands.check(predicate)


def is_owner_or_admin():
    """Verifica si es el owner del bot o admin del servidor."""
    async def predicate(ctx):
        if await ctx.bot.is_owner(ctx.author) or ctx.author.guild_permissions.administrator:
            return True
        raise commands.MissingPermissions(["administrator o owner del bot"])
    return commands.check(predicate)


def guild_only():
    """Verifica que el comando se ejecute en un servidor, no en DMs."""
    async def predicate(ctx):
        if ctx.guild is None:
            await ctx.send("❌ Este comando solo puede usarse en un servidor.")
            return False
        return True
    return commands.check(predicate)


def bot_has_permissions(**perms):
    """Verifica que el bot tenga los permisos especificados."""
    async def predicate(ctx):
        if ctx.guild is None:
            return True

        bot_perms = ctx.channel.permissions_for(ctx.guild.me)
        missing = [perm for perm, value in perms.items() if getattr(bot_perms, perm) != value]

        if not missing:
            return True

        raise commands.BotMissingPermissions(missing)

    return commands.check(predicate)


def cooldown_custom(rate: int, per: float, type=commands.BucketType.user):
    """Cooldown personalizado más flexible."""
    return commands.cooldown(rate, per, type)


def is_higher_role(ctx, target: discord.Member) -> bool:
    """Verifica si el usuario tiene un rol superior al objetivo."""
    if ctx.author == ctx.guild.owner:
        return True

    if target == ctx.guild.owner:
        return False

    return ctx.author.top_role > target.top_role
