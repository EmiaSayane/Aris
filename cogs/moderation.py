"""
Módulo de Moderación - Comandos y auto-moderación
"""

import discord
from discord.ext import commands, tasks
from datetime import datetime, timedelta
import asyncio
import json
import logging
from typing import Optional

from utils.embed_builder import EmbedBuilder
from utils.checks import is_mod, is_admin, is_higher_role
from utils.helpers import parse_time, format_time, can_moderate
from utils.database import (
    get_server_config, add_warning, get_user_warnings,
    clear_user_warnings, log_mod_action
)

logger = logging.getLogger(__name__)


class Moderation(commands.Cog):
    """Comandos de moderación y gestión del servidor."""

    def __init__(self, bot):
        self.bot = bot
        # Cargar palabras prohibidas
        try:
            with open('data/banned_words.json', 'r', encoding='utf-8') as f:
                self.banned_words = json.load(f)
        except:
            self.banned_words = []

        # Cargar dominios confiables
        try:
            with open('data/trusted_domains.json', 'r', encoding='utf-8') as f:
                self.trusted_domains = json.load(f)
        except:
            self.trusted_domains = []

        # Sistema anti-spam
        self.spam_tracker = {}  # {user_id: [timestamp1, timestamp2, ...]}
        self.message_tracker = {}  # {user_id: {message_content: count}}

    # ==================== COMANDOS DE MODERACIÓN BÁSICOS ====================

    @commands.command(name="warn")
    @commands.has_permissions(moderate_members=True)
    @commands.guild_only()
    async def warn_user(self, ctx, member: discord.Member, *, reason: str):
        """
        Advierte a un usuario.
        Uso: !warn @usuario razón
        """
        # Verificar jerarquía
        if not can_moderate(ctx.author, member):
            return await ctx.send("❌ No puedes advertir a este usuario (rol superior o igual).")

        if member.bot:
            return await ctx.send("❌ No puedes advertir a un bot.")

        # Añadir warn a la base de datos
        await add_warning(ctx.guild.id, member.id, ctx.author.id, reason)

        # Obtener número total de warns
        warns = await get_user_warnings(ctx.guild.id, member.id)
        warn_count = len(warns)

        # Enviar DM al usuario
        try:
            dm_embed = EmbedBuilder.warning_embed(
                "Has recibido una advertencia",
                f"**Servidor:** {ctx.guild.name}\n"
                f"**Razón:** {reason}\n"
                f"**Advertencias totales:** {warn_count}/3\n\n"
                f"Si acumulas 3 advertencias, serás sancionado automáticamente."
            )
            await member.send(embed=dm_embed)
        except:
            await ctx.send("⚠️ No se pudo enviar un DM al usuario.")

        # Embed de confirmación
        embed = EmbedBuilder.success_embed(
            "Usuario advertido",
            f"{member.mention} ha sido advertido.\n"
            f"**Razón:** {reason}\n"
            f"**Advertencias:** {warn_count}/3"
        )
        await ctx.send(embed=embed)

        # Enviar a mod log
        await self.send_mod_log(ctx.guild, "warn", member, ctx.author, reason)

        # Auto-acción si supera el umbral
        if warn_count >= 3:
            await ctx.send(f"⚠️ {member.mention} ha alcanzado 3 advertencias. Aplicando mute automático...")
            # Aplicar mute de 1 hora
            try:
                await member.timeout(timedelta(hours=1), reason="3 advertencias acumuladas")
                await ctx.send(f"✅ {member.mention} ha sido muteado por 1 hora automáticamente.")
            except Exception as e:
                logger.error(f"Error al mutear automáticamente: {e}")

    @commands.command(name="kick")
    @commands.has_permissions(kick_members=True)
    @commands.guild_only()
    async def kick_user(self, ctx, member: discord.Member, *, reason: str = "No especificada"):
        """
        Expulsa a un usuario del servidor.
        Uso: !kick @usuario [razón]
        """
        if not can_moderate(ctx.author, member):
            return await ctx.send("❌ No puedes expulsar a este usuario.")

        if member.bot:
            return await ctx.send("❌ No puedes expulsar a un bot.")

        # Intentar enviar DM antes de kickear
        try:
            dm_embed = EmbedBuilder.error_embed(
                "Has sido expulsado",
                f"**Servidor:** {ctx.guild.name}\n"
                f"**Razón:** {reason}\n"
                f"**Moderador:** {ctx.author}"
            )
            await member.send(embed=dm_embed)
        except:
            pass

        # Kick
        try:
            await member.kick(reason=f"{ctx.author}: {reason}")
        except Exception as e:
            return await ctx.send(f"❌ Error al expulsar: {e}")

        # Log
        await log_mod_action(ctx.guild.id, member.id, ctx.author.id, "kick", reason)

        # Confirmación
        embed = EmbedBuilder.success_embed(
            "Usuario expulsado",
            f"{member.mention} ha sido expulsado del servidor.\n"
            f"**Razón:** {reason}"
        )
        await ctx.send(embed=embed)

        # Mod log
        await self.send_mod_log(ctx.guild, "kick", member, ctx.author, reason)

    @commands.command(name="ban")
    @commands.has_permissions(ban_members=True)
    @commands.guild_only()
    async def ban_user(self, ctx, member: discord.Member, duration: Optional[str] = None, *, reason: str = "No especificada"):
        """
        Banea a un usuario del servidor.
        Uso: !ban @usuario [duración] [razón]
        Ejemplo: !ban @usuario 7d Spam
        """
        if not can_moderate(ctx.author, member):
            return await ctx.send("❌ No puedes banear a este usuario.")

        # Parsear duración si se proporciona
        temp_ban = False
        duration_seconds = None
        if duration:
            try:
                duration_seconds = parse_time(duration)
                temp_ban = True
            except:
                # Si no es una duración válida, es parte de la razón
                reason = f"{duration} {reason}"

        # Enviar DM
        try:
            dm_embed = EmbedBuilder.error_embed(
                "Has sido baneado",
                f"**Servidor:** {ctx.guild.name}\n"
                f"**Razón:** {reason}\n"
                f"**Duración:** {'Temporal (' + format_time(duration_seconds) + ')' if temp_ban else 'Permanente'}\n"
                f"**Moderador:** {ctx.author}"
            )
            await member.send(embed=dm_embed)
        except:
            pass

        # Ban
        try:
            await member.ban(reason=f"{ctx.author}: {reason}", delete_message_days=1)
        except Exception as e:
            return await ctx.send(f"❌ Error al banear: {e}")

        # Log
        await log_mod_action(ctx.guild.id, member.id, ctx.author.id, "ban", reason, duration_seconds)

        # Confirmación
        duration_text = f" durante {format_time(duration_seconds)}" if temp_ban else " permanentemente"
        embed = EmbedBuilder.success_embed(
            "Usuario baneado",
            f"{member.mention} ha sido baneado{duration_text}.\n"
            f"**Razón:** {reason}"
        )
        await ctx.send(embed=embed)

        # Mod log
        await self.send_mod_log(ctx.guild, "ban", member, ctx.author, reason, format_time(duration_seconds) if temp_ban else None)

        # Si es temporal, programar unban
        if temp_ban:
            await asyncio.sleep(duration_seconds)
            try:
                await ctx.guild.unban(member, reason="Ban temporal expirado")
                logger.info(f"Unbaneado automático: {member} en {ctx.guild}")
            except:
                pass

    @commands.command(name="unban")
    @commands.has_permissions(ban_members=True)
    @commands.guild_only()
    async def unban_user(self, ctx, user_id: int, *, reason: str = "No especificada"):
        """
        Desbanea a un usuario por su ID.
        Uso: !unban <user_id> [razón]
        """
        try:
            user = await self.bot.fetch_user(user_id)
        except:
            return await ctx.send("❌ No se pudo encontrar el usuario con ese ID.")

        try:
            await ctx.guild.unban(user, reason=f"{ctx.author}: {reason}")
        except Exception as e:
            return await ctx.send(f"❌ Error al desbanear: {e}")

        # Log
        await log_mod_action(ctx.guild.id, user.id, ctx.author.id, "unban", reason)

        # Confirmación
        embed = EmbedBuilder.success_embed(
            "Usuario desbaneado",
            f"{user.mention} ha sido desbaneado.\n"
            f"**Razón:** {reason}"
        )
        await ctx.send(embed=embed)

        # Mod log
        await self.send_mod_log(ctx.guild, "unban", user, ctx.author, reason)

    @commands.command(name="mute", aliases=["timeout"])
    @commands.has_permissions(moderate_members=True)
    @commands.guild_only()
    async def mute_user(self, ctx, member: discord.Member, duration: str, *, reason: str = "No especificada"):
        """
        Mutea a un usuario usando el sistema de timeout de Discord.
        Uso: !mute @usuario <duración> [razón]
        Ejemplo: !mute @usuario 10m Spam
        """
        if not can_moderate(ctx.author, member):
            return await ctx.send("❌ No puedes mutear a este usuario.")

        # Parsear duración
        try:
            duration_seconds = parse_time(duration)
            duration_delta = timedelta(seconds=duration_seconds)
        except:
            return await ctx.send("❌ Duración inválida. Usa: 10s, 5m, 2h, 1d")

        # Máximo 28 días (limitación de Discord)
        if duration_seconds > 2419200:  # 28 días
            return await ctx.send("❌ La duración máxima es de 28 días.")

        # Enviar DM
        try:
            dm_embed = EmbedBuilder.warning_embed(
                "Has sido silenciado",
                f"**Servidor:** {ctx.guild.name}\n"
                f"**Duración:** {format_time(duration_seconds)}\n"
                f"**Razón:** {reason}\n"
                f"**Moderador:** {ctx.author}"
            )
            await member.send(embed=dm_embed)
        except:
            pass

        # Mute
        try:
            await member.timeout(duration_delta, reason=f"{ctx.author}: {reason}")
        except Exception as e:
            return await ctx.send(f"❌ Error al mutear: {e}")

        # Log
        await log_mod_action(ctx.guild.id, member.id, ctx.author.id, "mute", reason, duration_seconds)

        # Confirmación
        embed = EmbedBuilder.success_embed(
            "Usuario silenciado",
            f"{member.mention} ha sido silenciado por {format_time(duration_seconds)}.\n"
            f"**Razón:** {reason}"
        )
        await ctx.send(embed=embed)

        # Mod log
        await self.send_mod_log(ctx.guild, "mute", member, ctx.author, reason, format_time(duration_seconds))

    @commands.command(name="unmute", aliases=["untimeout"])
    @commands.has_permissions(moderate_members=True)
    @commands.guild_only()
    async def unmute_user(self, ctx, member: discord.Member, *, reason: str = "No especificada"):
        """
        Desmutea a un usuario.
        Uso: !unmute @usuario [razón]
        """
        try:
            await member.timeout(None, reason=f"{ctx.author}: {reason}")
        except Exception as e:
            return await ctx.send(f"❌ Error al desmutear: {e}")

        # Log
        await log_mod_action(ctx.guild.id, member.id, ctx.author.id, "unmute", reason)

        # Confirmación
        embed = EmbedBuilder.success_embed(
            "Usuario desmuteado",
            f"{member.mention} puede hablar nuevamente.\n"
            f"**Razón:** {reason}"
        )
        await ctx.send(embed=embed)

        # Mod log
        await self.send_mod_log(ctx.guild, "unmute", member, ctx.author, reason)

    @commands.command(name="warns")
    @commands.has_permissions(moderate_members=True)
    @commands.guild_only()
    async def show_warns(self, ctx, member: discord.Member):
        """
        Muestra las advertencias de un usuario.
        Uso: !warns @usuario
        """
        warns = await get_user_warnings(ctx.guild.id, member.id, active_only=True)

        if not warns:
            return await ctx.send(f"✅ {member.mention} no tiene advertencias activas.")

        embed = discord.Embed(
            title=f"⚠️ Advertencias de {member.display_name}",
            color=discord.Color.orange()
        )
        embed.set_thumbnail(url=member.display_avatar.url)

        for i, warn in enumerate(warns, 1):
            moderator = ctx.guild.get_member(warn.moderator_id)
            mod_name = moderator.display_name if moderator else "Desconocido"

            embed.add_field(
                name=f"Warn #{i}",
                value=f"**Razón:** {warn.reason}\n"
                      f"**Por:** {mod_name}\n"
                      f"**Fecha:** {warn.timestamp.strftime('%Y-%m-%d %H:%M')}",
                inline=False
            )

        embed.set_footer(text=f"Total: {len(warns)} advertencia(s)")
        await ctx.send(embed=embed)

    @commands.command(name="clearwarns")
    @commands.has_permissions(moderate_members=True)
    @commands.guild_only()
    async def clear_warns(self, ctx, member: discord.Member):
        """
        Limpia todas las advertencias de un usuario.
        Uso: !clearwarns @usuario
        """
        count = await clear_user_warnings(ctx.guild.id, member.id)

        if count == 0:
            return await ctx.send(f"ℹ️ {member.mention} no tenía advertencias activas.")

        embed = EmbedBuilder.success_embed(
            "Advertencias limpiadas",
            f"Se han limpiado {count} advertencia(s) de {member.mention}."
        )
        await ctx.send(embed=embed)

        logger.info(f"{ctx.author} limpió {count} warns de {member} en {ctx.guild}")

    @commands.command(name="purge", aliases=["clear"])
    @commands.has_permissions(manage_messages=True)
    @commands.bot_has_permissions(manage_messages=True)
    @commands.guild_only()
    async def purge_messages(self, ctx, amount: int, member: Optional[discord.Member] = None):
        """
        Elimina mensajes del canal.
        Uso: !purge <cantidad> [@usuario]
        """
        if amount < 1 or amount > 100:
            return await ctx.send("❌ La cantidad debe estar entre 1 y 100.")

        # Eliminar el mensaje del comando primero
        await ctx.message.delete()

        # Función de check para filtrar mensajes
        def check(m):
            if member:
                return m.author == member
            return True

        try:
            deleted = await ctx.channel.purge(limit=amount, check=check)
            count = len(deleted)

            # Mensaje temporal de confirmación
            msg = await ctx.send(f"✅ {count} mensaje(s) eliminado(s).", delete_after=5)

            logger.info(f"{ctx.author} eliminó {count} mensajes en {ctx.channel} ({ctx.guild})")
        except Exception as e:
            await ctx.send(f"❌ Error al eliminar mensajes: {e}", delete_after=5)

    @commands.command(name="slowmode")
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    @commands.guild_only()
    async def set_slowmode(self, ctx, seconds: int):
        """
        Activa el modo lento en el canal.
        Uso: !slowmode <segundos>
        Usa 0 para desactivar.
        """
        if seconds < 0 or seconds > 21600:  # Máximo 6 horas
            return await ctx.send("❌ El slowmode debe estar entre 0 y 21600 segundos (6 horas).")

        try:
            await ctx.channel.edit(slowmode_delay=seconds)
        except Exception as e:
            return await ctx.send(f"❌ Error al configurar slowmode: {e}")

        if seconds == 0:
            embed = EmbedBuilder.success_embed(
                "Slowmode desactivado",
                f"El modo lento ha sido desactivado en {ctx.channel.mention}."
            )
        else:
            embed = EmbedBuilder.success_embed(
                "Slowmode activado",
                f"Modo lento configurado a {seconds} segundos en {ctx.channel.mention}."
            )

        await ctx.send(embed=embed)

    @commands.command(name="lockdown", aliases=["lock"])
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    @commands.guild_only()
    async def lockdown_channel(self, ctx, channel: Optional[discord.TextChannel] = None):
        """
        Bloquea un canal (quita permisos de enviar mensajes).
        Uso: !lockdown [#canal]
        """
        channel = channel or ctx.channel

        # Obtener el rol @everyone
        everyone = ctx.guild.default_role

        try:
            # Quitar permiso de enviar mensajes
            await channel.set_permissions(everyone, send_messages=False)
        except Exception as e:
            return await ctx.send(f"❌ Error al bloquear canal: {e}")

        embed = EmbedBuilder.success_embed(
            "Canal bloqueado",
            f"🔒 {channel.mention} ha sido bloqueado.\n"
            f"Los usuarios no podrán enviar mensajes."
        )
        await ctx.send(embed=embed)

        logger.info(f"{ctx.author} bloqueó {channel} en {ctx.guild}")

    @commands.command(name="unlock")
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    @commands.guild_only()
    async def unlock_channel(self, ctx, channel: Optional[discord.TextChannel] = None):
        """
        Desbloquea un canal.
        Uso: !unlock [#canal]
        """
        channel = channel or ctx.channel

        everyone = ctx.guild.default_role

        try:
            # Restaurar permiso neutral (None = usar permisos heredados)
            await channel.set_permissions(everyone, send_messages=None)
        except Exception as e:
            return await ctx.send(f"❌ Error al desbloquear canal: {e}")

        embed = EmbedBuilder.success_embed(
            "Canal desbloqueado",
            f"🔓 {channel.mention} ha sido desbloqueado.\n"
            f"Los usuarios pueden enviar mensajes nuevamente."
        )
        await ctx.send(embed=embed)

        logger.info(f"{ctx.author} desbloqueó {channel} en {ctx.guild}")

    # ==================== FUNCIONES AUXILIARES ====================

    async def send_mod_log(self, guild: discord.Guild, action: str, user: discord.User,
                          moderator: discord.User, reason: str, duration: str = None):
        """Envía un log de moderación al canal configurado."""
        config = await get_server_config(guild.id)

        if not config or not config.mod_log_channel_id:
            return

        channel = guild.get_channel(config.mod_log_channel_id)
        if not channel:
            return

        # Obtener número de caso
        from utils.database import get_next_case_number
        case_number = await get_next_case_number(guild.id)

        # Crear embed usando EmbedBuilder
        embed = EmbedBuilder.mod_log_embed(
            action, user, moderator, reason, case_number, duration
        )

        try:
            await channel.send(embed=embed)
        except:
            logger.warning(f"No se pudo enviar mod log en {guild}")


async def setup(bot):
    await bot.add_cog(Moderation(bot))
