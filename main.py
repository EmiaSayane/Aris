"""
Bot de Discord Modular - Aris
Bot completo con moderación, seguridad, social y administración.
"""

import discord
from discord.ext import commands, tasks
import os
import sys
import logging
from logging.handlers import RotatingFileHandler
from datetime import datetime
from dotenv import load_dotenv
import asyncio
from pathlib import Path

# Cargar variables de entorno
load_dotenv()

# Configuración de logging
log_level = os.getenv("LOG_LEVEL", "INFO")
logging.basicConfig(
    level=getattr(logging, log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        RotatingFileHandler(
            'logs/bot.log',
            maxBytes=5*1024*1024,  # 5 MB
            backupCount=5
        ),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Importar funciones de base de datos
from utils.database import init_db, close_db, get_server_config

# Variables de entorno
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
OWNER_ID = int(os.getenv("OWNER_ID", "0"))
DEFAULT_PREFIX = os.getenv("DEFAULT_PREFIX", "!")

if not DISCORD_TOKEN:
    logger.error("❌ ERROR: No se encontró DISCORD_TOKEN en las variables de entorno")
    sys.exit(1)


class ArisBot(commands.Bot):
    """Clase principal del bot con funcionalidad extendida."""

    def __init__(self):
        # Configurar intents necesarios
        intents = discord.Intents.default()
        intents.members = True  # Para eventos de miembros
        intents.guilds = True
        intents.messages = True
        intents.message_content = True
        intents.reactions = True
        intents.voice_states = True
        intents.moderation = True  # Para eventos de ban/unban

        super().__init__(
            command_prefix=self.get_prefix,
            intents=intents,
            help_command=None,  # Usaremos nuestro propio comando de ayuda
            case_insensitive=True,
            owner_id=OWNER_ID
        )

        self.start_time = datetime.utcnow()
        self.commands_executed = 0

    async def get_prefix(self, message):
        """Obtiene el prefijo personalizado por servidor o usa el por defecto."""
        if not message.guild:
            return commands.when_mentioned_or(DEFAULT_PREFIX)(self, message)

        try:
            config = await get_server_config(message.guild.id)
            prefix = config.prefix if config else DEFAULT_PREFIX
            return commands.when_mentioned_or(prefix)(self, message)
        except:
            return commands.when_mentioned_or(DEFAULT_PREFIX)(self, message)

    async def setup_hook(self):
        """Se ejecuta cuando el bot se está preparando para conectarse."""
        # Inicializar base de datos
        logger.info("🔄 Inicializando base de datos...")
        db_init = await init_db()

        if not db_init:
            logger.error("❌ No se pudo inicializar la base de datos")
            sys.exit(1)

        # Cargar cogs automáticamente
        await self.load_cogs()

        # Sincronizar slash commands (comentar si no usas slash commands aún)
        # await self.tree.sync()
        # logger.info("✅ Slash commands sincronizados")

    async def load_cogs(self):
        """Carga todos los cogs del directorio /cogs automáticamente."""
        cogs_dir = Path("cogs")
        cogs_loaded = 0
        cogs_failed = 0

        if not cogs_dir.exists():
            logger.warning("⚠️  Directorio 'cogs' no encontrado")
            return

        for file in cogs_dir.glob("*.py"):
            if file.name.startswith("_"):
                continue

            cog_name = f"cogs.{file.stem}"

            try:
                await self.load_extension(cog_name)
                logger.info(f"✅ Cog cargado: {cog_name}")
                cogs_loaded += 1
            except Exception as e:
                logger.error(f"❌ Error al cargar {cog_name}: {e}")
                cogs_failed += 1

        logger.info(f"📦 Cogs cargados: {cogs_loaded} | Fallidos: {cogs_failed}")

    async def on_ready(self):
        """Se ejecuta cuando el bot está completamente conectado."""
        logger.info("=" * 50)
        logger.info(f"🤖 Bot conectado como: {self.user.name} (ID: {self.user.id})")
        logger.info(f"📊 Servidores: {len(self.guilds)}")

        total_members = sum(guild.member_count for guild in self.guilds)
        logger.info(f"👥 Usuarios totales: {total_members}")

        logger.info(f"🐍 Discord.py versión: {discord.__version__}")
        logger.info(f"🔧 Prefijo por defecto: {DEFAULT_PREFIX}")
        logger.info("=" * 50)

        # Iniciar tarea de cambio de status
        if not self.change_status.is_running():
            self.change_status.start()

    @tasks.loop(minutes=5)
    async def change_status(self):
        """Cambia el status del bot cada 5 minutos."""
        statuses = [
            discord.Activity(type=discord.ActivityType.watching, name=f"{len(self.guilds)} servidores"),
            discord.Activity(type=discord.ActivityType.listening, name=f"{DEFAULT_PREFIX}help"),
            discord.Activity(type=discord.ActivityType.watching, name="por tu seguridad 🛡️"),
            discord.Game(name=f"con {len(self.users)} usuarios"),
        ]

        # Rotar status
        if not hasattr(self, '_status_index'):
            self._status_index = 0

        await self.change_presence(activity=statuses[self._status_index])
        self._status_index = (self._status_index + 1) % len(statuses)

    @change_status.before_loop
    async def before_change_status(self):
        """Espera a que el bot esté listo antes de cambiar status."""
        await self.wait_until_ready()

    async def on_guild_join(self, guild: discord.Guild):
        """Se ejecuta cuando el bot se une a un nuevo servidor."""
        logger.info(f"✨ Bot añadido al servidor: {guild.name} (ID: {guild.id})")

        # Crear configuración por defecto
        await get_server_config(guild.id)

        # Intentar enviar mensaje de bienvenida al owner
        try:
            owner = guild.owner
            if owner:
                embed = discord.Embed(
                    title="¡Gracias por añadir Aris!",
                    description=(
                        f"Hola {owner.mention}, gracias por añadir Aris a **{guild.name}**!\n\n"
                        f"Para empezar, usa `{DEFAULT_PREFIX}setup` para configurar el bot.\n"
                        f"Usa `{DEFAULT_PREFIX}help` para ver todos los comandos disponibles.\n\n"
                        "**Características principales:**\n"
                        "🛡️ Moderación avanzada\n"
                        "🔒 Protección contra raids y spam\n"
                        "📊 Sistema de niveles\n"
                        "🔧 Herramientas de ciberseguridad\n"
                        "🎉 Comandos de diversión\n\n"
                        "Si necesitas ayuda, consulta la documentación."
                    ),
                    color=discord.Color.green()
                )
                embed.set_thumbnail(url=self.user.display_avatar.url)
                await owner.send(embed=embed)
        except:
            pass

    async def on_guild_remove(self, guild: discord.Guild):
        """Se ejecuta cuando el bot es removido de un servidor."""
        logger.info(f"👋 Bot removido del servidor: {guild.name} (ID: {guild.id})")

        # Opcional: Limpiar datos del servidor (o mantener backup)
        # Por ahora solo logueamos

    async def on_command(self, ctx):
        """Se ejecuta antes de cada comando."""
        self.commands_executed += 1

        # Loguear comando ejecutado
        logger.info(
            f"💬 Comando: {ctx.command} | Usuario: {ctx.author} "
            f"| Servidor: {ctx.guild.name if ctx.guild else 'DM'}"
        )

    async def on_command_error(self, ctx, error):
        """Manejador global de errores de comandos."""

        # Ignorar comandos no encontrados
        if isinstance(error, commands.CommandNotFound):
            return

        # Usuario sin permisos
        if isinstance(error, commands.MissingPermissions):
            await ctx.send(
                f"❌ No tienes permisos suficientes para ejecutar este comando.\n"
                f"Permisos necesarios: {', '.join(error.missing_permissions)}"
            )
            return

        # Bot sin permisos
        if isinstance(error, commands.BotMissingPermissions):
            await ctx.send(
                f"❌ No tengo permisos suficientes para ejecutar este comando.\n"
                f"Permisos necesarios: {', '.join(error.missing_permissions)}"
            )
            return

        # Comando en cooldown
        if isinstance(error, commands.CommandOnCooldown):
            await ctx.send(
                f"⏰ Este comando está en cooldown. "
                f"Intenta de nuevo en {error.retry_after:.1f} segundos."
            )
            return

        # Argumentos faltantes
        if isinstance(error, commands.MissingRequiredArgument):
            await ctx.send(
                f"❌ Falta el argumento: `{error.param.name}`\n"
                f"Uso correcto: `{ctx.prefix}{ctx.command.qualified_name} {ctx.command.signature}`"
            )
            return

        # Argumento inválido
        if isinstance(error, commands.BadArgument):
            await ctx.send(
                f"❌ Argumento inválido.\n"
                f"Uso correcto: `{ctx.prefix}{ctx.command.qualified_name} {ctx.command.signature}`"
            )
            return

        # Error no específico
        logger.error(f"❌ Error en comando {ctx.command}: {error}", exc_info=error)
        await ctx.send(
            "❌ Ocurrió un error al ejecutar el comando. "
            "El error ha sido registrado."
        )

    async def close(self):
        """Cierra el bot y limpia recursos."""
        logger.info("🔄 Cerrando bot...")

        # Cerrar conexión de base de datos
        await close_db()

        await super().close()
        logger.info("✅ Bot cerrado correctamente")


# Crear instancia del bot
bot = ArisBot()


# Comandos owner-only para gestión de cogs
@bot.command(name="reload", hidden=True)
@commands.is_owner()
async def reload_cog(ctx, cog: str):
    """Recarga un cog. Solo para el owner."""
    try:
        await bot.reload_extension(f"cogs.{cog}")
        await ctx.send(f"✅ Cog `{cog}` recargado correctamente.")
        logger.info(f"🔄 Cog recargado: cogs.{cog}")
    except Exception as e:
        await ctx.send(f"❌ Error al recargar el cog: {e}")
        logger.error(f"❌ Error al recargar cog {cog}: {e}")


@bot.command(name="load", hidden=True)
@commands.is_owner()
async def load_cog(ctx, cog: str):
    """Carga un cog. Solo para el owner."""
    try:
        await bot.load_extension(f"cogs.{cog}")
        await ctx.send(f"✅ Cog `{cog}` cargado correctamente.")
        logger.info(f"✅ Cog cargado: cogs.{cog}")
    except Exception as e:
        await ctx.send(f"❌ Error al cargar el cog: {e}")
        logger.error(f"❌ Error al cargar cog {cog}: {e}")


@bot.command(name="unload", hidden=True)
@commands.is_owner()
async def unload_cog(ctx, cog: str):
    """Descarga un cog. Solo para el owner."""
    try:
        await bot.unload_extension(f"cogs.{cog}")
        await ctx.send(f"✅ Cog `{cog}` descargado correctamente.")
        logger.info(f"📤 Cog descargado: cogs.{cog}")
    except Exception as e:
        await ctx.send(f"❌ Error al descargar el cog: {e}")
        logger.error(f"❌ Error al descargar cog {cog}: {e}")


@bot.command(name="shutdown", hidden=True)
@commands.is_owner()
async def shutdown(ctx):
    """Apaga el bot. Solo para el owner."""
    await ctx.send("👋 Apagando bot...")
    logger.info("🛑 Bot apagado por el owner")
    await bot.close()


async def main():
    """Función principal para ejecutar el bot."""
    try:
        logger.info("🚀 Iniciando bot...")
        await bot.start(DISCORD_TOKEN)
    except KeyboardInterrupt:
        logger.info("⚠️  Bot interrumpido por el usuario")
    except Exception as e:
        logger.error(f"❌ Error fatal: {e}", exc_info=True)
    finally:
        if not bot.is_closed():
            await bot.close()


if __name__ == "__main__":
    asyncio.run(main())
