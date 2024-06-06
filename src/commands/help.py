import discord
from discord.ext import commands

class Help(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="help")
    async def help_command(self, ctx):
        help_text = """
        **Comandos disponibles:**
        - !analyze_ip <IP> : Analiza una dirección IP.
        - !analyze_url <URL> : Analiza una URL.
        """
        await ctx.send(help_text)

def setup(bot):
    bot.add_cog(Help(bot))
