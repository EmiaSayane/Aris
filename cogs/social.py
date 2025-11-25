"""
Módulo Social - Sistema de niveles, XP y bienvenidas
"""

import discord
from discord.ext import commands
from datetime import datetime, timedelta
import random
import logging

from utils.embed_builder import EmbedBuilder
from utils.database import (
    get_server_config, update_user_xp, get_user_level,
    get_leaderboard
)
from utils.helpers import calculate_xp_for_level, xp_to_next_level

logger = logging.getLogger(__name__)


class Social(commands.Cog):
    """Sistema de niveles, XP y características sociales."""

    def __init__(self, bot):
        self.bot = bot
        self.xp_cooldown = {}  # {(guild_id, user_id): timestamp}

    # ==================== SISTEMA DE NIVELES ====================

    @commands.Cog.listener()
    async def on_message(self, message):
        """Otorga XP por cada mensaje (con cooldown)."""
        # Ignorar bots y DMs
        if message.author.bot or not message.guild:
            return

        # Ignorar comandos
        ctx = await self.bot.get_context(message)
        if ctx.valid:
            return

        # Verificar cooldown (1 minuto)
        key = (message.guild.id, message.author.id)
        now = datetime.utcnow()

        if key in self.xp_cooldown:
            last_xp = self.xp_cooldown[key]
            if now - last_xp < timedelta(minutes=1):
                return

        # Otorgar XP aleatorio (15-25)
        xp_gain = random.randint(15, 25)

        # Actualizar XP en base de datos
        leveled_up, new_level = await update_user_xp(
            message.guild.id,
            message.author.id,
            xp_gain
        )

        # Actualizar cooldown
        self.xp_cooldown[key] = now

        # Si subió de nivel, enviar mensaje
        if leveled_up:
            user_data = await get_user_level(message.guild.id, message.author.id)

            config = await get_server_config(message.guild.id)
            channel_id = config.level_channel_id if config else None

            # Canal para anuncios de nivel
            if channel_id:
                channel = message.guild.get_channel(channel_id)
            else:
                channel = message.channel

            if channel:
                embed = EmbedBuilder.level_up_embed(
                    message.author,
                    new_level,
                    user_data.xp if user_data else 0
                )

                try:
                    await channel.send(embed=embed)
                except:
                    pass

    @commands.command(name="level", aliases=["lvl", "rank"])
    @commands.guild_only()
    async def show_level(self, ctx, member: discord.Member = None):
        """
        Muestra el nivel y XP de un usuario.
        Uso: !level [@usuario]
        """
        member = member or ctx.author

        user_data = await get_user_level(ctx.guild.id, member.id)

        if not user_data:
            return await ctx.send(f"{member.mention} aún no tiene XP en este servidor.")

        # Calcular XP para siguiente nivel
        xp_needed = xp_to_next_level(user_data.xp)

        embed = discord.Embed(
            title=f"📊 Nivel de {member.display_name}",
            color=member.color
        )
        embed.set_thumbnail(url=member.display_avatar.url)

        embed.add_field(name="Nivel", value=str(user_data.level), inline=True)
        embed.add_field(name="XP Total", value=str(user_data.xp), inline=True)
        embed.add_field(name="Mensajes", value=str(user_data.messages_sent), inline=True)
        embed.add_field(
            name="Progreso al siguiente nivel",
            value=f"{xp_needed} XP restantes",
            inline=False
        )

        await ctx.send(embed=embed)

    @commands.command(name="leaderboard", aliases=["lb", "top"])
    @commands.guild_only()
    async def show_leaderboard(self, ctx, page: int = 1):
        """
        Muestra el ranking de niveles del servidor.
        Uso: !leaderboard [página]
        """
        if page < 1:
            page = 1

        # Obtener top 10
        top_users = await get_leaderboard(ctx.guild.id, limit=10)

        if not top_users:
            return await ctx.send("📊 No hay datos de niveles aún en este servidor.")

        embed = discord.Embed(
            title=f"🏆 Ranking de {ctx.guild.name}",
            description="Top 10 usuarios por XP",
            color=discord.Color.gold()
        )

        # Emojis para top 3
        medals = ["🥇", "🥈", "🥉"]

        for i, user_data in enumerate(top_users, 1):
            member = ctx.guild.get_member(user_data.user_id)
            name = member.display_name if member else f"Usuario {user_data.user_id}"

            medal = medals[i-1] if i <= 3 else f"**#{i}**"

            embed.add_field(
                name=f"{medal} {name}",
                value=f"Nivel {user_data.level} • {user_data.xp} XP",
                inline=False
            )

        embed.set_footer(text=f"Página {page}")

        await ctx.send(embed=embed)

    # ==================== SISTEMA DE BIENVENIDA ====================

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        """Envía mensaje de bienvenida cuando alguien se une."""
        config = await get_server_config(member.guild.id)

        if not config or not config.welcome_channel_id:
            return

        channel = member.guild.get_channel(config.welcome_channel_id)
        if not channel:
            return

        # Mensaje personalizado o por defecto
        if config.welcome_message:
            message = config.welcome_message
            message = message.replace("{user}", member.mention)
            message = message.replace("{username}", str(member))
            message = message.replace("{server}", member.guild.name)
            message = message.replace("{membercount}", str(member.guild.member_count))
        else:
            message = (
                f"¡Bienvenido {member.mention} a **{member.guild.name}**!\n"
                f"Ahora somos **{member.guild.member_count}** miembros."
            )

        embed = discord.Embed(
            title="👋 ¡Nuevo miembro!",
            description=message,
            color=discord.Color.green()
        )
        embed.set_thumbnail(url=member.display_avatar.url)
        embed.set_footer(text=f"ID: {member.id}")

        try:
            await channel.send(embed=embed)
        except:
            pass

        # DM de bienvenida (si está habilitado)
        if config.welcome_dm_enabled:
            try:
                dm_embed = discord.Embed(
                    title=f"¡Bienvenido a {member.guild.name}!",
                    description=(
                        f"Hola {member.mention}!\n\n"
                        f"Gracias por unirte a nuestro servidor. "
                        f"Asegúrate de leer las reglas y diviértete!"
                    ),
                    color=discord.Color.blue()
                )
                dm_embed.set_thumbnail(url=member.guild.icon.url if member.guild.icon else None)

                await member.send(embed=dm_embed)
            except:
                pass

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member):
        """Registra cuando alguien abandona el servidor."""
        config = await get_server_config(member.guild.id)

        if not config or not config.join_log_enabled or not config.mod_log_channel_id:
            return

        channel = member.guild.get_channel(config.mod_log_channel_id)
        if not channel:
            return

        embed = discord.Embed(
            title="👋 Miembro salió",
            description=f"{member.mention} ({member})",
            color=discord.Color.orange()
        )
        embed.set_thumbnail(url=member.display_avatar.url)
        embed.add_field(name="ID", value=str(member.id))
        embed.add_field(name="Miembros restantes", value=str(member.guild.member_count))
        embed.timestamp = datetime.utcnow()

        try:
            await channel.send(embed=embed)
        except:
            pass

    # ==================== COMANDOS SOCIALES ====================

    @commands.command(name="poll")
    @commands.guild_only()
    async def create_poll(self, ctx, *, question_and_options: str):
        """
        Crea una encuesta con opciones.
        Uso: !poll <pregunta> | <opción1> | <opción2> | ...
        Ejemplo: !poll ¿Qué prefieres? | Pizza | Hamburguesa | Tacos
        """
        parts = question_and_options.split('|')

        if len(parts) < 3:
            return await ctx.send(
                "❌ Formato incorrecto.\n"
                "Uso: `!poll <pregunta> | <opción1> | <opción2> | ...`"
            )

        question = parts[0].strip()
        options = [opt.strip() for opt in parts[1:]]

        if len(options) > 10:
            return await ctx.send("❌ Máximo 10 opciones permitidas.")

        # Emojis numéricos
        number_emojis = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]

        embed = discord.Embed(
            title="📊 Encuesta",
            description=f"**{question}**",
            color=discord.Color.blue()
        )

        for i, option in enumerate(options):
            embed.add_field(
                name=f"{number_emojis[i]} Opción {i+1}",
                value=option,
                inline=False
            )

        embed.set_footer(text=f"Encuesta creada por {ctx.author}")

        poll_message = await ctx.send(embed=embed)

        # Añadir reacciones
        for i in range(len(options)):
            await poll_message.add_reaction(number_emojis[i])

    @commands.command(name="avatar", aliases=["av", "pfp"])
    async def show_avatar(self, ctx, member: discord.Member = None):
        """
        Muestra el avatar de un usuario en alta resolución.
        Uso: !avatar [@usuario]
        """
        member = member or ctx.author

        embed = discord.Embed(
            title=f"Avatar de {member.display_name}",
            color=member.color
        )
        embed.set_image(url=member.display_avatar.url)
        embed.add_field(
            name="Link directo",
            value=f"[Descargar]({member.display_avatar.url})"
        )

        await ctx.send(embed=embed)

    @commands.command(name="serverinfo", aliases=["si"])
    @commands.guild_only()
    async def server_info(self, ctx):
        """
        Muestra información completa del servidor.
        Uso: !serverinfo
        """
        guild = ctx.guild

        embed = discord.Embed(
            title=f"📊 Información de {guild.name}",
            color=discord.Color.blue()
        )

        if guild.icon:
            embed.set_thumbnail(url=guild.icon.url)

        # Información básica
        embed.add_field(name="ID", value=guild.id, inline=True)
        embed.add_field(name="Dueño", value=guild.owner.mention, inline=True)
        embed.add_field(
            name="Creado",
            value=guild.created_at.strftime('%Y-%m-%d'),
            inline=True
        )

        # Miembros
        total_members = guild.member_count
        bots = sum(1 for m in guild.members if m.bot)
        humans = total_members - bots

        embed.add_field(
            name="Miembros",
            value=f"Total: {total_members}\nHumanos: {humans}\nBots: {bots}",
            inline=True
        )

        # Canales
        text_channels = len(guild.text_channels)
        voice_channels = len(guild.voice_channels)
        categories = len(guild.categories)

        embed.add_field(
            name="Canales",
            value=f"Texto: {text_channels}\nVoz: {voice_channels}\nCategorías: {categories}",
            inline=True
        )

        # Otros
        embed.add_field(name="Roles", value=len(guild.roles), inline=True)
        embed.add_field(name="Emojis", value=len(guild.emojis), inline=True)
        embed.add_field(
            name="Nivel de verificación",
            value=str(guild.verification_level).replace('_', ' ').title(),
            inline=True
        )

        # Boost
        if guild.premium_subscription_count:
            embed.add_field(
                name="Boosts",
                value=f"Nivel {guild.premium_tier} ({guild.premium_subscription_count} boosts)",
                inline=True
            )

        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Social(bot))
