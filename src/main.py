import discord
from discord.ext import commands
import sys
import os

# Agregar el directorio raíz al sys.path para encontrar los módulos correctamente
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config.settings import DISCORD_TOKEN, COMMAND_PREFIX

initial_extensions = [
    'src.commands.analyze_ip',
    'src.commands.analyze_url',
    'src.commands.help',
    'src.commands.meme'
]

# Definir los intents
intents = discord.Intents.default()
intents.message_content = True  # Habilitar los intents para recibir el contenido de los mensajes

bot = commands.Bot(command_prefix=COMMAND_PREFIX, intents=intents)

# Manejo de eventos para confirmar la conexión del bot
@bot.event
async def on_ready():
    print(f'Bot conectado como {bot.user}')

async def load_extensions():
    for extension in initial_extensions:
        try:
            await bot.load_extension(extension)
        except Exception as e:
            print(f'Error al cargar la extensión {extension}: {e}')

if __name__ == "__main__":
    # Cargar las extensiones y luego iniciar el bot
    async def main():
        await load_extensions()
        await bot.start(DISCORD_TOKEN)

    import asyncio
    asyncio.run(main())
