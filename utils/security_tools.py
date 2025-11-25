"""
Herramientas de seguridad para análisis y verificación.
"""

import re
import urllib.parse
from datetime import datetime, timedelta
import discord
import aiohttp
import validators
from typing import Tuple, List, Optional


def is_url_safe(url: str, trusted_domains: List[str]) -> bool:
    """Verifica si una URL es segura según dominios confiables."""
    try:
        domain = extract_domain(url)
        return any(trusted in domain for trusted in trusted_domains)
    except:
        return False


def extract_domain(url: str) -> str:
    """Extrae el dominio de una URL."""
    try:
        parsed = urllib.parse.urlparse(url)
        domain = parsed.netloc or parsed.path
        # Remover www. si existe
        if domain.startswith('www.'):
            domain = domain[4:]
        return domain.lower()
    except:
        return ""


async def resolve_url_redirects(url: str, max_redirects: int = 5) -> str:
    """Sigue los redirects de una URL y retorna la URL final."""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, allow_redirects=True, timeout=aiohttp.ClientTimeout(total=10)) as response:
                return str(response.url)
    except:
        return url


def check_cyrillic_chars(text: str) -> bool:
    """Detecta caracteres cirílicos en un texto (común en phishing)."""
    cyrillic_pattern = re.compile(r'[а-яА-ЯЁё]')
    return bool(cyrillic_pattern.search(text))


def calculate_account_age(user: discord.User) -> timedelta:
    """Calcula la edad de una cuenta de Discord."""
    return datetime.utcnow() - user.created_at


def is_suspicious_account(user: discord.Member) -> Tuple[bool, List[str]]:
    """
    Analiza si una cuenta es sospechosa.
    Retorna (is_suspicious, [razones]).
    """
    reasons = []
    score = 0

    # Cuenta nueva (menos de 7 días)
    account_age = calculate_account_age(user)
    if account_age < timedelta(days=7):
        reasons.append(f"Cuenta nueva ({account_age.days} días)")
        score += 3

    # Sin avatar personalizado
    if user.avatar is None or user.display_avatar == user.default_avatar:
        reasons.append("Sin avatar personalizado")
        score += 2

    # Nombre sospechoso (muchos números o caracteres especiales)
    name = user.name.lower()
    num_count = sum(c.isdigit() for c in name)
    if num_count > len(name) / 2:
        reasons.append("Nombre con muchos números")
        score += 2

    # Username con patrón de Discord default (ej: discord_user_1234)
    if re.match(r'^discord.*\d{4}$', name):
        reasons.append("Patrón de nombre por defecto")
        score += 2

    # Determinar si es sospechoso (score >= 4)
    is_suspicious = score >= 4

    return is_suspicious, reasons


def contains_discord_invite(text: str) -> Tuple[bool, Optional[str]]:
    """Detecta invitaciones de Discord en un texto."""
    # Patrones comunes de invitaciones de Discord
    patterns = [
        r'discord\.gg/([a-zA-Z0-9]+)',
        r'discord\.com/invite/([a-zA-Z0-9]+)',
        r'discordapp\.com/invite/([a-zA-Z0-9]+)'
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return True, match.group(1)

    return False, None


def extract_urls(text: str) -> List[str]:
    """Extrae todas las URLs de un texto."""
    # Patrón mejorado para detectar URLs
    url_pattern = re.compile(
        r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    )
    return url_pattern.findall(text)


def is_valid_url(url: str) -> bool:
    """Valida si una cadena es una URL válida."""
    return validators.url(url) is True


def calculate_caps_percentage(text: str) -> float:
    """Calcula el porcentaje de mayúsculas en un texto."""
    if len(text) == 0:
        return 0.0

    letters = [c for c in text if c.isalpha()]
    if len(letters) == 0:
        return 0.0

    caps = sum(1 for c in letters if c.isupper())
    return (caps / len(letters)) * 100


def is_spam_content(text: str, threshold: int = 70) -> bool:
    """Detecta si un mensaje tiene demasiadas mayúsculas (spam)."""
    if len(text) < 10:  # Mensajes muy cortos no cuentan
        return False

    caps_percentage = calculate_caps_percentage(text)
    return caps_percentage >= threshold


async def check_url_safety_api(url: str, api_key: str = None) -> dict:
    """
    Verifica la seguridad de una URL usando Google Safe Browsing API.
    Requiere una API key de Google.
    """
    if not api_key:
        return {"safe": None, "error": "No API key provided"}

    api_url = f"https://safebrowsing.googleapis.com/v4/threatMatches:find?key={api_key}"

    body = {
        "client": {
            "clientId": "aris-discord-bot",
            "clientVersion": "1.0"
        },
        "threatInfo": {
            "threatTypes": ["MALWARE", "SOCIAL_ENGINEERING", "UNWANTED_SOFTWARE"],
            "platformTypes": ["ANY_PLATFORM"],
            "threatEntryTypes": ["URL"],
            "threatEntries": [{"url": url}]
        }
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(api_url, json=body) as response:
                data = await response.json()

                if "matches" in data:
                    return {"safe": False, "threats": data["matches"]}
                else:
                    return {"safe": True, "threats": []}
    except Exception as e:
        return {"safe": None, "error": str(e)}


def format_account_age(user: discord.User) -> str:
    """Formatea la edad de una cuenta en formato legible."""
    age = calculate_account_age(user)
    days = age.days
    years = days // 365
    months = (days % 365) // 30
    remaining_days = (days % 365) % 30

    parts = []
    if years > 0:
        parts.append(f"{years} año{'s' if years != 1 else ''}")
    if months > 0:
        parts.append(f"{months} mes{'es' if months != 1 else ''}")
    if remaining_days > 0 or not parts:
        parts.append(f"{remaining_days} día{'s' if remaining_days != 1 else ''}")

    return ", ".join(parts)


def generate_captcha_text(length: int = 6) -> str:
    """Genera un texto aleatorio para CAPTCHA."""
    import random
    import string
    chars = string.ascii_uppercase + string.digits
    # Evitar caracteres confusos
    chars = chars.replace('O', '').replace('0', '').replace('I', '').replace('1', '')
    return ''.join(random.choice(chars) for _ in range(length))
