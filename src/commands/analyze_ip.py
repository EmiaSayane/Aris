import discord
from discord.ext import commands
from src.utils.virus_total import analyze_ip

class AnalyzeIP(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="analyze_ip")
    async def analyze_ip_command(self, ctx, ip: str):
        result = analyze_ip(ip)
        await ctx.send(result)

def setup(bot):
    bot.add_cog(AnalyzeIP(bot))
