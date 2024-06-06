import discord
from discord.ext import commands
from src.utils.virus_total import analyze_url

class AnalyzeURL(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="analyze_url")
    async def analyze_url_command(self, ctx, url: str):
        result = analyze_url(url)
        await ctx.send(result)

def setup(bot):
    bot.add_cog(AnalyzeURL(bot))
