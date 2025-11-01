import discord
from discord.ext import commands
from config.settings import COMMAND_PREFIX

class Help(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name='help')
    async def help_command(self, ctx):
        """Muestra la ayuda de comandos disponibles"""
        embed = discord.Embed(
            title="🤖 Ayuda de Aris Bot",
            description="Lista de comandos disponibles",
            color=0x8673A1
        )

        embed.add_field(
            name=f"{COMMAND_PREFIX}help",
            value="Muestra este mensaje de ayuda",
            inline=False
        )

        embed.add_field(
            name=f"{COMMAND_PREFIX}analyze <IP>",
            value="Analiza una dirección IP usando VirusTotal",
            inline=False
        )

        embed.add_field(
            name=f"{COMMAND_PREFIX}analyze_url <URL>",
            value="Analiza una URL usando VirusTotal",
            inline=False
        )

        embed.set_footer(text=f"Usa {COMMAND_PREFIX}<comando> para ejecutar un comando")

        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Help(bot))
