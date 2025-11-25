"""
Módulo de Administración - Configuración y gestión del bot
"""

import discord
from discord.ext import commands
import logging

from utils.embed_builder import EmbedBuilder
from utils.checks import is_admin
from utils.database import get_server_config, update_server_config

logger = logging.getLogger(__name__)


class Admin(commands.Cog):
    """Comandos de administración y configuración del servidor."""

    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="setup")
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def setup_wizard(self, ctx):
        """
        Inicia el asistente de configuración del bot.
        Uso: !setup
        """
        embed = EmbedBuilder.info_embed(
            "Asistente de Configuración",
            "¡Bienvenido al asistente de configuración de Aris!\n\n"
            "Usa los siguientes comandos para configurar el bot:\n\n"
            "**Prefijo:**\n"
            "`!config set prefix <nuevo_prefijo>`\n\n"
            "**Canales:**\n"
            "`!setmodlog #canal` - Canal de logs de moderación\n"
            "`!setwelcome #canal` - Canal de bienvenidas\n"
            "`!setlevelchannel #canal` - Canal de anuncios de nivel\n\n"
            "**Seguridad:**\n"
            "`!config set antispam on/off`\n"
            "`!config set antiraid on/off`\n"
            "`!config set verification on/off`\n\n"
            "**Bienvenidas:**\n"
            "`!welcomemessage <mensaje>` - Personalizar mensaje\n"
            "`!welcomedm on/off` - DM de bienvenida\n\n"
            "Para ver la configuración actual, usa `!config view`"
        )

        await ctx.send(embed=embed)

    @commands.command(name="config")
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def config_command(self, ctx, action: str = None, setting: str = None, *, value: str = None):
        """
        Ver o modificar la configuración del servidor.
        Uso: !config view
        Uso: !config set <setting> <value>
        """
        if not action:
            return await ctx.send("Uso: `!config view` o `!config set <setting> <value>`")

        if action.lower() == "view":
            # Mostrar configuración actual
            config = await get_server_config(ctx.guild.id)

            embed = discord.Embed(
                title=f"⚙️ Configuración de {ctx.guild.name}",
                color=discord.Color.blue()
            )

            embed.add_field(name="Prefijo", value=config.prefix, inline=True)

            # Canales
            mod_log = f"<#{config.mod_log_channel_id}>" if config.mod_log_channel_id else "No configurado"
            welcome = f"<#{config.welcome_channel_id}>" if config.welcome_channel_id else "No configurado"
            level = f"<#{config.level_channel_id}>" if config.level_channel_id else "No configurado"

            embed.add_field(name="Canal de Mod Log", value=mod_log, inline=True)
            embed.add_field(name="Canal de Bienvenida", value=welcome, inline=True)
            embed.add_field(name="Canal de Niveles", value=level, inline=True)

            # Seguridad
            embed.add_field(
                name="Anti-Spam",
                value="✅ Activado" if config.antispam_enabled else "❌ Desactivado",
                inline=True
            )
            embed.add_field(
                name="Anti-Raid",
                value="✅ Activado" if config.antiraid_enabled else "❌ Desactivado",
                inline=True
            )
            embed.add_field(
                name="Verificación",
                value="✅ Activada" if config.verification_enabled else "❌ Desactivada",
                inline=True
            )

            # Bienvenida
            embed.add_field(
                name="DM de Bienvenida",
                value="✅ Activado" if config.welcome_dm_enabled else "❌ Desactivado",
                inline=True
            )

            await ctx.send(embed=embed)

        elif action.lower() == "set":
            if not setting or not value:
                return await ctx.send("❌ Uso: `!config set <setting> <value>`")

            # Configuraciones disponibles
            valid_settings = {
                'prefix': 'prefix',
                'antispam': 'antispam_enabled',
                'antiraid': 'antiraid_enabled',
                'verification': 'verification_enabled',
                'welcomedm': 'welcome_dm_enabled'
            }

            setting_lower = setting.lower()

            if setting_lower not in valid_settings:
                return await ctx.send(
                    f"❌ Setting inválido. Válidos: {', '.join(valid_settings.keys())}"
                )

            db_field = valid_settings[setting_lower]

            # Convertir valor
            if setting_lower == 'prefix':
                new_value = value[:10]  # Máximo 10 caracteres
            else:
                # Boolean settings
                if value.lower() not in ['on', 'off', 'true', 'false', '1', '0']:
                    return await ctx.send("❌ Valor inválido. Usa: on/off")

                new_value = value.lower() in ['on', 'true', '1']

            # Actualizar en BD
            await update_server_config(ctx.guild.id, **{db_field: new_value})

            embed = EmbedBuilder.success_embed(
                "Configuración actualizada",
                f"**{setting}** ha sido configurado a: `{value}`"
            )
            await ctx.send(embed=embed)

        else:
            await ctx.send("❌ Acción inválida. Usa: `view` o `set`")

    @commands.command(name="setmodlog")
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def set_mod_log(self, ctx, channel: discord.TextChannel):
        """
        Configura el canal de logs de moderación.
        Uso: !setmodlog #canal
        """
        await update_server_config(ctx.guild.id, mod_log_channel_id=channel.id)

        embed = EmbedBuilder.success_embed(
            "Canal de Mod Log configurado",
            f"Los logs de moderación se enviarán a {channel.mention}"
        )
        await ctx.send(embed=embed)

    @commands.command(name="setwelcome")
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def set_welcome_channel(self, ctx, channel: discord.TextChannel):
        """
        Configura el canal de bienvenidas.
        Uso: !setwelcome #canal
        """
        await update_server_config(ctx.guild.id, welcome_channel_id=channel.id)

        embed = EmbedBuilder.success_embed(
            "Canal de bienvenida configurado",
            f"Los mensajes de bienvenida se enviarán a {channel.mention}"
        )
        await ctx.send(embed=embed)

    @commands.command(name="setlevelchannel")
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def set_level_channel(self, ctx, channel: discord.TextChannel):
        """
        Configura el canal para anuncios de nivel.
        Uso: !setlevelchannel #canal
        """
        await update_server_config(ctx.guild.id, level_channel_id=channel.id)

        embed = EmbedBuilder.success_embed(
            "Canal de niveles configurado",
            f"Los anuncios de nivel se enviarán a {channel.mention}"
        )
        await ctx.send(embed=embed)

    @commands.command(name="welcomemessage")
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def set_welcome_message(self, ctx, *, message: str):
        """
        Configura el mensaje de bienvenida personalizado.
        Variables: {user}, {username}, {server}, {membercount}
        Uso: !welcomemessage <mensaje>
        """
        await update_server_config(ctx.guild.id, welcome_message=message)

        embed = EmbedBuilder.success_embed(
            "Mensaje de bienvenida configurado",
            f"**Nuevo mensaje:**\n{message}\n\n"
            "**Variables disponibles:**\n"
            "`{user}` - Mención del usuario\n"
            "`{username}` - Nombre del usuario\n"
            "`{server}` - Nombre del servidor\n"
            "`{membercount}` - Número de miembros"
        )
        await ctx.send(embed=embed)

    @commands.command(name="welcometest")
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def test_welcome(self, ctx):
        """
        Prueba el mensaje de bienvenida.
        Uso: !welcometest
        """
        config = await get_server_config(ctx.guild.id)

        if not config.welcome_message:
            return await ctx.send("❌ No hay un mensaje de bienvenida configurado.")

        # Simular mensaje de bienvenida
        message = config.welcome_message
        message = message.replace("{user}", ctx.author.mention)
        message = message.replace("{username}", str(ctx.author))
        message = message.replace("{server}", ctx.guild.name)
        message = message.replace("{membercount}", str(ctx.guild.member_count))

        embed = discord.Embed(
            title="👋 ¡Nuevo miembro! (TEST)",
            description=message,
            color=discord.Color.green()
        )
        embed.set_thumbnail(url=ctx.author.display_avatar.url)
        embed.set_footer(text="Esto es una prueba")

        await ctx.send(embed=embed)

    @commands.command(name="welcomedm")
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def toggle_welcome_dm(self, ctx, action: str):
        """
        Activa o desactiva el DM de bienvenida.
        Uso: !welcomedm <on/off>
        """
        if action.lower() not in ['on', 'off']:
            return await ctx.send("❌ Uso: `!welcomedm on/off`")

        enabled = action.lower() == 'on'
        await update_server_config(ctx.guild.id, welcome_dm_enabled=enabled)

        status = "activado" if enabled else "desactivado"
        embed = EmbedBuilder.success_embed(
            "DM de bienvenida actualizado",
            f"El DM de bienvenida ha sido **{status}**."
        )
        await ctx.send(embed=embed)

    @commands.command(name="autorole")
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def set_autorole(self, ctx, role: discord.Role):
        """
        Configura un rol que se asigna automáticamente al unirse.
        Uso: !autorole @rol
        """
        await update_server_config(ctx.guild.id, autorole_id=role.id)

        embed = EmbedBuilder.success_embed(
            "Auto-rol configurado",
            f"Los nuevos miembros recibirán automáticamente el rol {role.mention}"
        )
        await ctx.send(embed=embed)

    @commands.command(name="prefix")
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def change_prefix(self, ctx, new_prefix: str):
        """
        Cambia el prefijo de comandos del servidor.
        Uso: !prefix <nuevo_prefijo>
        """
        if len(new_prefix) > 10:
            return await ctx.send("❌ El prefijo debe tener máximo 10 caracteres.")

        await update_server_config(ctx.guild.id, prefix=new_prefix)

        embed = EmbedBuilder.success_embed(
            "Prefijo actualizado",
            f"El nuevo prefijo es: `{new_prefix}`\n"
            f"Ejemplo: `{new_prefix}help`"
        )
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Admin(bot))
