"""
Funciones auxiliares generales.
"""

import re
from typing import List, Any
from datetime import timedelta
import discord


def parse_time(time_string: str) -> int:
    """
    Convierte una cadena de tiempo a segundos.
    Ejemplos: "10s", "5m", "2h", "1d"
    """
    time_regex = re.compile(r'(\d+)([smhd])')
    match = time_regex.match(time_string.lower())

    if not match:
        raise ValueError("Formato de tiempo inválido. Usa: 10s, 5m, 2h, 1d")

    amount, unit = match.groups()
    amount = int(amount)

    units = {
        's': 1,           # segundos
        'm': 60,          # minutos
        'h': 3600,        # horas
        'd': 86400        # días
    }

    return amount * units[unit]


def format_time(seconds: int) -> str:
    """Convierte segundos a formato legible (ej: "2h 30m 15s")."""
    if seconds == 0:
        return "0s"

    days = seconds // 86400
    hours = (seconds % 86400) // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60

    parts = []
    if days > 0:
        parts.append(f"{days}d")
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0:
        parts.append(f"{minutes}m")
    if secs > 0:
        parts.append(f"{secs}s")

    return " ".join(parts)


def format_timedelta(td: timedelta) -> str:
    """Formatea un timedelta a formato legible."""
    return format_time(int(td.total_seconds()))


def paginate_list(items: List[Any], per_page: int = 10) -> List[List[Any]]:
    """Divide una lista en páginas de tamaño especificado."""
    return [items[i:i + per_page] for i in range(0, len(items), per_page)]


def truncate_text(text: str, max_length: int, suffix: str = "...") -> str:
    """Trunca un texto a una longitud máxima."""
    if len(text) <= max_length:
        return text

    return text[:max_length - len(suffix)] + suffix


def get_user_color(member: discord.Member) -> discord.Color:
    """Obtiene el color del rol más alto de un usuario."""
    if member.color != discord.Color.default():
        return member.color
    return discord.Color.blue()


def format_number(number: int) -> str:
    """Formatea un número con separadores de miles."""
    return "{:,}".format(number)


def clean_text(text: str, max_length: int = 1024) -> str:
    """Limpia un texto removiendo menciones masivas y truncando."""
    # Remover @everyone y @here
    text = text.replace("@everyone", "@\u200beveryone")
    text = text.replace("@here", "@\u200bhere")

    # Truncar si es muy largo
    if len(text) > max_length:
        text = truncate_text(text, max_length)

    return text


def get_emoji_unicode(emoji_name: str) -> str:
    """Obtiene el unicode de un emoji por nombre."""
    emojis = {
        "check": "✅",
        "cross": "❌",
        "warning": "⚠️",
        "info": "ℹ️",
        "lock": "🔒",
        "unlock": "🔓",
        "shield": "🛡️",
        "hammer": "🔨",
        "boot": "👢",
        "mute": "🔇",
        "unmute": "🔊",
        "trophy": "🏆",
        "star": "⭐",
        "fire": "🔥",
        "rocket": "🚀",
        "party": "🎉"
    }
    return emojis.get(emoji_name.lower(), "❓")


def mentions_count(text: str) -> int:
    """Cuenta el número de menciones en un texto."""
    return len(re.findall(r'<@!?\d+>', text))


def get_role_hierarchy_position(member: discord.Member) -> int:
    """Obtiene la posición jerárquica del rol más alto de un miembro."""
    return member.top_role.position


def can_moderate(moderator: discord.Member, target: discord.Member) -> bool:
    """Verifica si un moderador puede moderar a un usuario objetivo."""
    # El owner del servidor siempre puede moderar
    if moderator == moderator.guild.owner:
        return True

    # No se puede moderar al owner
    if target == target.guild.owner:
        return False

    # Verificar jerarquía de roles
    return moderator.top_role > target.top_role


def split_message(text: str, max_length: int = 2000) -> List[str]:
    """Divide un mensaje largo en múltiples mensajes."""
    if len(text) <= max_length:
        return [text]

    messages = []
    while text:
        if len(text) <= max_length:
            messages.append(text)
            break

        # Intentar dividir en una nueva línea
        split_pos = text.rfind('\n', 0, max_length)
        if split_pos == -1:
            # Si no hay nueva línea, dividir en un espacio
            split_pos = text.rfind(' ', 0, max_length)
            if split_pos == -1:
                # Si no hay espacio, dividir forzosamente
                split_pos = max_length

        messages.append(text[:split_pos])
        text = text[split_pos:].lstrip()

    return messages


def get_member_status_emoji(member: discord.Member) -> str:
    """Obtiene el emoji del estado de un miembro."""
    status_emojis = {
        discord.Status.online: "🟢",
        discord.Status.idle: "🟡",
        discord.Status.dnd: "🔴",
        discord.Status.offline: "⚫"
    }
    return status_emojis.get(member.status, "⚫")


def calculate_xp_for_level(level: int) -> int:
    """Calcula el XP total necesario para alcanzar un nivel."""
    return level * 100


def calculate_level_from_xp(xp: int) -> int:
    """Calcula el nivel basado en XP."""
    return xp // 100


def xp_to_next_level(current_xp: int) -> int:
    """Calcula cuánto XP falta para el siguiente nivel."""
    current_level = calculate_level_from_xp(current_xp)
    next_level_xp = calculate_xp_for_level(current_level + 1)
    return next_level_xp - current_xp


def format_permissions(permissions: discord.Permissions) -> str:
    """Formatea permisos de Discord en una lista legible."""
    perm_names = {
        "administrator": "Administrador",
        "manage_guild": "Gestionar Servidor",
        "manage_roles": "Gestionar Roles",
        "manage_channels": "Gestionar Canales",
        "kick_members": "Expulsar Miembros",
        "ban_members": "Banear Miembros",
        "manage_messages": "Gestionar Mensajes",
        "mention_everyone": "Mencionar Everyone",
        "view_audit_log": "Ver Registro de Auditoría"
    }

    important_perms = [
        name for name, value in permissions
        if value and name in perm_names
    ]

    if not important_perms:
        return "Ninguno"

    return ", ".join(perm_names[perm] for perm in important_perms)
