import discord
from discord.ext import commands
import sys
import os

# Agregar el directorio raíz al sys.path para encontrar los módulos correctamente
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config.settings import DISCORD_TOKEN

initial_extensions = [
    'src.commands.analyze_ip',
    'src.commands.analyze_url',
    'src.commands.help'
]

bot = commands.Bot(command_prefix="!")

if __name__ == "__main__":
    for extension in initial_extensions:
        bot.load_extension(extension)
    bot.run(DISCORD_TOKEN)
