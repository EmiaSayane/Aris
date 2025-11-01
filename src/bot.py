"""
Core del bot Aris
Gestiona la inicialización y carga de módulos
"""

import discord
from discord.ext import commands
from pathlib import Path
import importlib
import sys

from config.settings import COMMAND_PREFIX


class ArisBot(commands.Bot):
    """Clase principal del bot Aris"""

    def __init__(self):
        # Configurar intents
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        intents.guilds = True

        # Inicializar el bot
        super().__init__(
            command_prefix=COMMAND_PREFIX,
            intents=intents,
            help_command=None  # Usaremos un comando de ayuda personalizado
        )

        # Variables de estado
        self.modules_loaded = []
        self.modules_failed = []

    async def setup_hook(self):
        """
        Hook que se ejecuta antes de iniciar el bot.
        Aquí cargamos todos los módulos.
        """
        print("📦 Cargando módulos...")

        # Cargar módulos de comandos
        await self._load_modules_from_directory("src/modules/commands", "command")

        # Cargar módulos de eventos
        await self._load_modules_from_directory("src/modules/events", "event")

        # Cargar módulos de tareas (opcional)
        await self._load_modules_from_directory("src/modules/tasks", "task")

        # Resumen de carga
        print(f"✅ Módulos cargados: {len(self.modules_loaded)}")
        if self.modules_failed:
            print(f"❌ Módulos fallidos: {len(self.modules_failed)}")
            for module in self.modules_failed:
                print(f"   - {module}")

    async def _load_modules_from_directory(self, directory: str, module_type: str):
        """
        Carga todos los módulos de un directorio específico

        Args:
            directory: Ruta del directorio con los módulos
            module_type: Tipo de módulo (command, event, task)
        """
        module_path = Path(directory)

        # Si el directorio no existe, crearlo
        if not module_path.exists():
            module_path.mkdir(parents=True, exist_ok=True)
            # Crear __init__.py si no existe
            init_file = module_path / "__init__.py"
            if not init_file.exists():
                init_file.write_text("")
            return

        # Buscar todos los archivos .py (excepto __init__.py)
        python_files = [
            f for f in module_path.glob("*.py")
            if f.name != "__init__.py"
        ]

        for file in python_files:
            # Construir el nombre del módulo
            module_name = f"{directory.replace('/', '.')}.{file.stem}"

            try:
                # Cargar el módulo como extensión
                await self.load_extension(module_name)
                self.modules_loaded.append(f"{module_type}: {file.stem}")
                print(f"   ✓ {module_type.capitalize()}: {file.stem}")

            except Exception as e:
                self.modules_failed.append(f"{module_type}: {file.stem} - {str(e)}")
                print(f"   ✗ {module_type.capitalize()}: {file.stem} - Error: {e}")

    async def on_ready(self):
        """Evento que se ejecuta cuando el bot está listo"""
        print(f"\n{'='*50}")
        print(f"🤖 Bot: {self.user.name}")
        print(f"🆔 ID: {self.user.id}")
        print(f"🌐 Servidores: {len(self.guilds)}")
        print(f"👥 Usuarios: {sum(guild.member_count for guild in self.guilds)}")
        print(f"{'='*50}\n")
        print(f"✅ {self.user.name} está listo y operativo!")

    async def on_command_error(self, ctx, error):
        """Manejador global de errores de comandos"""
        if isinstance(error, commands.CommandNotFound):
            await ctx.send(f"❌ Comando no encontrado. Usa `{COMMAND_PREFIX}help` para ver los comandos disponibles.")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send(f"❌ Falta un argumento requerido: `{error.param.name}`")
        elif isinstance(error, commands.MissingPermissions):
            await ctx.send("❌ No tienes permisos para ejecutar este comando.")
        else:
            print(f"Error en comando: {error}")
            await ctx.send(f"❌ Ocurrió un error al ejecutar el comando.")
