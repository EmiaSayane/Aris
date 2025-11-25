"""
Módulo de utilidades para el bot Aris.
"""

from .embed_builder import EmbedBuilder
from .checks import is_mod, is_admin, is_owner_or_admin, guild_only, bot_has_permissions
from .helpers import parse_time, format_time, paginate_list, truncate_text, get_user_color
from .security_tools import (
    is_url_safe, extract_domain, check_cyrillic_chars,
    calculate_account_age, is_suspicious_account, contains_discord_invite
)

__all__ = [
    'EmbedBuilder',
    'is_mod',
    'is_admin',
    'is_owner_or_admin',
    'guild_only',
    'bot_has_permissions',
    'parse_time',
    'format_time',
    'paginate_list',
    'truncate_text',
    'get_user_color',
    'is_url_safe',
    'extract_domain',
    'check_cyrillic_chars',
    'calculate_account_age',
    'is_suspicious_account',
    'contains_discord_invite'
]
