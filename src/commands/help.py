import discord
from discord.ext import commands

class Help(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name='custom_help')  # Cambiar el nombre del comando para evitar conflictos
    async def custom_help(self, ctx):
        await ctx.send('Este es el mensaje de ayuda personalizado')

async def setup(bot):
    await bot.add_cog(Help(bot))
