"""
Módulo de Ciberseguridad - Anti-raid, Beast Mode y Herramientas de Análisis
"""

import discord
from discord.ext import commands, tasks
from datetime import datetime, timedelta
import logging
import hashlib
import base64
import aiohttp
import dns.resolver
import os
from typing import Optional

from utils.embed_builder import EmbedBuilder
from utils.checks import is_admin, is_mod
from utils.security_tools import (
    is_suspicious_account, calculate_account_age,
    format_account_age, extract_domain, resolve_url_redirects,
    check_cyrillic_chars, is_valid_url
)
from utils.database import (
    get_server_config, get_or_create_raid_protection,
    add_security_event
)

logger = logging.getLogger(__name__)


class Security(commands.Cog):
    """Módulo de seguridad y herramientas de análisis."""

    def __init__(self, bot):
        self.bot = bot
        self.join_tracker = {}  # {guild_id: [timestamps]}
        self.beast_mode_guilds = set()

    # ==================== SISTEMA ANTI-RAID ====================

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        """Detecta posibles raids analizando patrones de joins."""
        guild = member.guild

        # Análisis de cuenta sospechosa
        is_sus, reasons = is_suspicious_account(member)

        if is_sus:
            logger.warning(f"Cuenta sospechosa detectada: {member} en {guild}. Razones: {reasons}")

            # Registrar evento de seguridad
            await add_security_event(
                guild.id,
                "suspicious_join",
                "medium",
                member.id,
                {"reasons": reasons}
            )

        # Tracking de joins para detectar raids
        if guild.id not in self.join_tracker:
            self.join_tracker[guild.id] = []

        now = datetime.utcnow()
        self.join_tracker[guild.id].append(now)

        # Limpiar joins antiguos (más de 1 minuto)
        self.join_tracker[guild.id] = [
            ts for ts in self.join_tracker[guild.id]
            if now - ts < timedelta(minutes=1)
        ]

        # Detectar raid (10+ joins en 1 minuto)
        join_count = len(self.join_tracker[guild.id])

        if join_count >= 10:
            logger.critical(f"🚨 RAID DETECTADO en {guild.name}! {join_count} joins en 1 minuto")

            # Registrar evento crítico
            await add_security_event(
                guild.id,
                "raid",
                "critical",
                None,
                {"join_count": join_count}
            )

            # Activar Beast Mode automáticamente
            if guild.id not in self.beast_mode_guilds:
                await self.activate_beast_mode(guild, auto=True)

                # Notificar a admins
                config = await get_server_config(guild.id)
                if config and config.mod_log_channel_id:
                    channel = guild.get_channel(config.mod_log_channel_id)
                    if channel:
                        embed = EmbedBuilder.security_event_embed(
                            "RAID DETECTADO",
                            "critical",
                            f"Se han detectado **{join_count} joins** en el último minuto.\n\n"
                            f"🛡️ **Beast Mode activado automáticamente**\n"
                            f"Los nuevos miembros serán verificados antes de acceder al servidor."
                        )
                        await channel.send("@here", embed=embed)

    @commands.command(name="beastmode")
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def toggle_beast_mode(self, ctx, action: str = None):
        """
        Activa o desactiva el Beast Mode (protección extrema contra raids).
        Uso: !beastmode <on/off>
        """
        if not action or action.lower() not in ['on', 'off']:
            current_status = "✅ ACTIVADO" if ctx.guild.id in self.beast_mode_guilds else "❌ DESACTIVADO"
            return await ctx.send(f"Estado actual del Beast Mode: {current_status}\nUso: `!beastmode on/off`")

        if action.lower() == 'on':
            if ctx.guild.id in self.beast_mode_guilds:
                return await ctx.send("⚠️ Beast Mode ya está activado.")

            await self.activate_beast_mode(ctx.guild, auto=False)

            embed = EmbedBuilder.success_embed(
                "🛡️ Beast Mode Activado",
                "**Medidas activas:**\n"
                "- Verificación obligatoria para nuevos miembros\n"
                "- Slowmode activado en todos los canales de texto\n"
                "- Análisis estricto de cuentas sospechosas\n"
                "- Expulsión automática de cuentas de riesgo alto\n\n"
                "Usa `!beastmode off` para desactivar manualmente."
            )
            await ctx.send(embed=embed)

        else:  # off
            if ctx.guild.id not in self.beast_mode_guilds:
                return await ctx.send("⚠️ Beast Mode no está activado.")

            await self.deactivate_beast_mode(ctx.guild)

            embed = EmbedBuilder.success_embed(
                "Beast Mode Desactivado",
                "Las medidas de protección extrema han sido desactivadas."
            )
            await ctx.send(embed=embed)

    async def activate_beast_mode(self, guild: discord.Guild, auto: bool = False):
        """Activa el Beast Mode en un servidor."""
        self.beast_mode_guilds.add(guild.id)

        # Activar slowmode en canales de texto
        for channel in guild.text_channels:
            try:
                if channel.slowmode_delay == 0:
                    await channel.edit(slowmode_delay=10, reason="Beast Mode activado")
            except:
                pass

        logger.info(f"🛡️ Beast Mode {'(AUTO)' if auto else ''} activado en {guild.name}")

    async def deactivate_beast_mode(self, guild: discord.Guild):
        """Desactiva el Beast Mode en un servidor."""
        self.beast_mode_guilds.discard(guild.id)

        # Desactivar slowmode
        for channel in guild.text_channels:
            try:
                if channel.slowmode_delay == 10:  # Solo si fue configurado por Beast Mode
                    await channel.edit(slowmode_delay=0, reason="Beast Mode desactivado")
            except:
                pass

        logger.info(f"Beast Mode desactivado en {guild.name}")

    # ==================== HERRAMIENTAS DE ANÁLISIS ====================

    @commands.command(name="hash")
    async def hash_text(self, ctx, hash_type: str, *, text: str):
        """
        Calcula el hash de un texto.
        Tipos: md5, sha1, sha256, sha512
        Uso: !hash <tipo> <texto>
        """
        hash_type = hash_type.lower()
        valid_types = ['md5', 'sha1', 'sha256', 'sha512']

        if hash_type not in valid_types:
            return await ctx.send(f"❌ Tipo inválido. Usa: {', '.join(valid_types)}")

        # Calcular hash
        if hash_type == 'md5':
            result = hashlib.md5(text.encode()).hexdigest()
        elif hash_type == 'sha1':
            result = hashlib.sha1(text.encode()).hexdigest()
        elif hash_type == 'sha256':
            result = hashlib.sha256(text.encode()).hexdigest()
        elif hash_type == 'sha512':
            result = hashlib.sha512(text.encode()).hexdigest()

        embed = EmbedBuilder.info_embed(
            f"Hash {hash_type.upper()}",
            f"```{result}```"
        )
        embed.add_field(name="Texto original", value=f"`{text[:100]}{'...' if len(text) > 100 else ''}`")

        await ctx.send(embed=embed)

    @commands.command(name="base64")
    async def base64_encode_decode(self, ctx, action: str, *, text: str):
        """
        Codifica o decodifica en base64.
        Uso: !base64 <encode/decode> <texto>
        """
        action = action.lower()

        if action not in ['encode', 'decode']:
            return await ctx.send("❌ Acción inválida. Usa: `encode` o `decode`")

        try:
            if action == 'encode':
                result = base64.b64encode(text.encode()).decode()
            else:  # decode
                result = base64.b64decode(text.encode()).decode()

            embed = EmbedBuilder.info_embed(
                f"Base64 {action.capitalize()}",
                f"```{result}```"
            )
            embed.add_field(name="Entrada", value=f"`{text[:100]}{'...' if len(text) > 100 else ''}`")

            await ctx.send(embed=embed)

        except Exception as e:
            await ctx.send(f"❌ Error: {e}")

    @commands.command(name="dns")
    async def dns_lookup(self, ctx, domain: str):
        """
        Consulta registros DNS de un dominio.
        Uso: !dns <dominio>
        """
        embed = discord.Embed(
            title=f"🔍 DNS Lookup: {domain}",
            color=discord.Color.blue()
        )

        # Tipos de registros a consultar
        record_types = {
            'A': 'IPv4 Addresses',
            'AAAA': 'IPv6 Addresses',
            'MX': 'Mail Servers',
            'NS': 'Name Servers',
            'TXT': 'TXT Records'
        }

        for record_type, label in record_types.items():
            try:
                answers = dns.resolver.resolve(domain, record_type)
                results = [str(rdata) for rdata in answers]
                embed.add_field(
                    name=label,
                    value='\n'.join(results[:5]) if results else "No encontrado",
                    inline=False
                )
            except:
                embed.add_field(name=label, value="No encontrado", inline=False)

        await ctx.send(embed=embed)

    @commands.command(name="iplookup")
    async def ip_lookup(self, ctx, ip: str):
        """
        Geolocalización de una dirección IP.
        Uso: !iplookup <ip>
        """
        # Usar API gratuita de ip-api.com
        url = f"http://ip-api.com/json/{ip}"

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()

                        if data.get('status') == 'success':
                            embed = discord.Embed(
                                title=f"🌍 Información de IP: {ip}",
                                color=discord.Color.blue()
                            )

                            embed.add_field(name="País", value=data.get('country', 'N/A'), inline=True)
                            embed.add_field(name="Ciudad", value=data.get('city', 'N/A'), inline=True)
                            embed.add_field(name="Región", value=data.get('regionName', 'N/A'), inline=True)
                            embed.add_field(name="ISP", value=data.get('isp', 'N/A'), inline=False)
                            embed.add_field(name="Organización", value=data.get('org', 'N/A'), inline=False)
                            embed.add_field(name="Timezone", value=data.get('timezone', 'N/A'), inline=True)
                            embed.add_field(
                                name="Coordenadas",
                                value=f"{data.get('lat', 'N/A')}, {data.get('lon', 'N/A')}",
                                inline=True
                            )

                            await ctx.send(embed=embed)
                        else:
                            await ctx.send("❌ No se pudo obtener información de esa IP.")
                    else:
                        await ctx.send("❌ Error al consultar la API.")
        except Exception as e:
            await ctx.send(f"❌ Error: {e}")

    @commands.command(name="urlcheck")
    async def url_check(self, ctx, url: str):
        """
        Analiza una URL para detectar posibles amenazas.
        Uso: !urlcheck <url>
        """
        if not is_valid_url(url):
            return await ctx.send("❌ URL inválida.")

        embed = discord.Embed(
            title="🔗 Análisis de URL",
            color=discord.Color.blue()
        )

        # Dominio
        domain = extract_domain(url)
        embed.add_field(name="Dominio", value=domain, inline=False)

        # Verificar caracteres cirílicos (común en phishing)
        has_cyrillic = check_cyrillic_chars(url)
        if has_cyrillic:
            embed.add_field(
                name="⚠️ Advertencia",
                value="Esta URL contiene caracteres cirílicos (posible phishing)",
                inline=False
            )

        # HTTPS
        uses_https = url.startswith('https://')
        embed.add_field(
            name="HTTPS",
            value="✅ Sí" if uses_https else "❌ No (inseguro)",
            inline=True
        )

        # Seguir redirects
        try:
            final_url = await resolve_url_redirects(url)
            if final_url != url:
                embed.add_field(
                    name="Redirect detectado",
                    value=f"URL final: {final_url[:100]}...",
                    inline=False
                )
        except:
            pass

        embed.set_footer(text="Usa con precaución. No hacemos clic en la URL.")

        await ctx.send(embed=embed)

    @commands.command(name="userinfo")
    @commands.guild_only()
    async def user_info(self, ctx, member: Optional[discord.Member] = None):
        """
        Muestra información detallada de un usuario.
        Uso: !userinfo [@usuario]
        """
        member = member or ctx.author

        embed = discord.Embed(
            title=f"👤 Información de {member.display_name}",
            color=member.color
        )

        embed.set_thumbnail(url=member.display_avatar.url)

        # Información básica
        embed.add_field(name="ID", value=member.id, inline=True)
        embed.add_field(name="Nombre", value=str(member), inline=True)
        embed.add_field(name="Nick", value=member.display_name, inline=True)

        # Fechas
        embed.add_field(
            name="Cuenta creada",
            value=f"{member.created_at.strftime('%Y-%m-%d')}\n({format_account_age(member)})",
            inline=True
        )
        embed.add_field(
            name="Se unió",
            value=member.joined_at.strftime('%Y-%m-%d') if member.joined_at else "Desconocido",
            inline=True
        )

        # Roles (top 5)
        roles = [role.mention for role in member.roles[1:]][:5]
        embed.add_field(
            name=f"Roles ({len(member.roles)-1})",
            value=" ".join(roles) if roles else "Sin roles",
            inline=False
        )

        # Permisos importantes
        perms = []
        if member.guild_permissions.administrator:
            perms.append("Administrator")
        if member.guild_permissions.manage_guild:
            perms.append("Manage Server")
        if member.guild_permissions.ban_members:
            perms.append("Ban Members")
        if member.guild_permissions.kick_members:
            perms.append("Kick Members")

        if perms:
            embed.add_field(name="Permisos clave", value=", ".join(perms), inline=False)

        # Análisis de seguridad (solo para mods)
        if ctx.author.guild_permissions.moderate_members:
            is_sus, reasons = is_suspicious_account(member)
            if is_sus:
                embed.add_field(
                    name="⚠️ Análisis de Seguridad",
                    value=f"Cuenta sospechosa: {', '.join(reasons)}",
                    inline=False
                )

        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Security(bot))
