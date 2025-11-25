"""
Constructor de embeds con estilos predefinidos.
"""

import discord
from datetime import datetime


class EmbedBuilder:
    """Clase para crear embeds con estilos consistentes."""

    @staticmethod
    def success_embed(title: str, description: str) -> discord.Embed:
        """Crea un embed de éxito (verde)."""
        embed = discord.Embed(
            title=f"✅ {title}",
            description=description,
            color=discord.Color.green(),
            timestamp=datetime.utcnow()
        )
        embed.set_footer(text="Aris Bot")
        return embed

    @staticmethod
    def error_embed(title: str, description: str) -> discord.Embed:
        """Crea un embed de error (rojo)."""
        embed = discord.Embed(
            title=f"❌ {title}",
            description=description,
            color=discord.Color.red(),
            timestamp=datetime.utcnow()
        )
        embed.set_footer(text="Aris Bot")
        return embed

    @staticmethod
    def info_embed(title: str, description: str) -> discord.Embed:
        """Crea un embed informativo (azul)."""
        embed = discord.Embed(
            title=f"ℹ️ {title}",
            description=description,
            color=discord.Color.blue(),
            timestamp=datetime.utcnow()
        )
        embed.set_footer(text="Aris Bot")
        return embed

    @staticmethod
    def warning_embed(title: str, description: str) -> discord.Embed:
        """Crea un embed de advertencia (naranja)."""
        embed = discord.Embed(
            title=f"⚠️ {title}",
            description=description,
            color=discord.Color.orange(),
            timestamp=datetime.utcnow()
        )
        embed.set_footer(text="Aris Bot")
        return embed

    @staticmethod
    def mod_log_embed(action_type: str, user: discord.Member, moderator: discord.Member,
                     reason: str, case_number: int, duration: str = None) -> discord.Embed:
        """Crea un embed para logs de moderación."""

        # Colores según acción
        colors = {
            "ban": discord.Color.red(),
            "kick": discord.Color.orange(),
            "warn": discord.Color.yellow(),
            "mute": discord.Color.orange(),
            "unmute": discord.Color.green(),
            "unban": discord.Color.green()
        }

        # Emojis según acción
        emojis = {
            "ban": "🔨",
            "kick": "👢",
            "warn": "⚠️",
            "mute": "🔇",
            "unmute": "🔊",
            "unban": "✅"
        }

        color = colors.get(action_type.lower(), discord.Color.blue())
        emoji = emojis.get(action_type.lower(), "📝")

        embed = discord.Embed(
            title=f"{emoji} {action_type.capitalize()}",
            color=color,
            timestamp=datetime.utcnow()
        )

        embed.add_field(name="Usuario", value=f"{user.mention} ({user})", inline=True)
        embed.add_field(name="ID", value=str(user.id), inline=True)
        embed.add_field(name="Moderador", value=f"{moderator.mention}", inline=True)
        embed.add_field(name="Razón", value=reason, inline=False)

        if duration:
            embed.add_field(name="Duración", value=duration, inline=True)

        embed.set_thumbnail(url=user.display_avatar.url)
        embed.set_footer(text=f"Caso #{case_number}")

        return embed

    @staticmethod
    def security_event_embed(event_type: str, severity: str, details: str) -> discord.Embed:
        """Crea un embed para eventos de seguridad."""

        # Colores según severidad
        severity_colors = {
            "low": discord.Color.blue(),
            "medium": discord.Color.yellow(),
            "high": discord.Color.orange(),
            "critical": discord.Color.red()
        }

        # Emojis según severidad
        severity_emojis = {
            "low": "🔵",
            "medium": "🟡",
            "high": "🟠",
            "critical": "🔴"
        }

        color = severity_colors.get(severity.lower(), discord.Color.blue())
        emoji = severity_emojis.get(severity.lower(), "⚠️")

        embed = discord.Embed(
            title=f"{emoji} Evento de Seguridad: {event_type}",
            description=details,
            color=color,
            timestamp=datetime.utcnow()
        )

        embed.add_field(name="Severidad", value=severity.upper(), inline=True)
        embed.set_footer(text="Sistema de Seguridad Aris")

        return embed

    @staticmethod
    def level_up_embed(user: discord.Member, new_level: int, xp: int) -> discord.Embed:
        """Crea un embed para subida de nivel."""
        embed = discord.Embed(
            title="🎉 ¡Subida de Nivel!",
            description=f"{user.mention} ha alcanzado el **Nivel {new_level}**!",
            color=discord.Color.gold(),
            timestamp=datetime.utcnow()
        )

        embed.add_field(name="Nivel", value=str(new_level), inline=True)
        embed.add_field(name="XP Total", value=str(xp), inline=True)

        embed.set_thumbnail(url=user.display_avatar.url)
        embed.set_footer(text="Sistema de Niveles")

        return embed
