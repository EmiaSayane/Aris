#Importacion y configuracion inicial
import discord
from discord.ext import commands
import aiohttp #Biblioteca para hacer solicitudes HTTP asíncronas.
import os
from config.settings import VIRUSTOTAL_API_KEY

class AnalyzeIP(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def analyze(self, ctx, ip: str):
        url = f'https://www.virustotal.com/api/v3/ip_addresses/{ip}'
        headers = {
            'x-apikey': VIRUSTOTAL_API_KEY
        }
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    # Formatear la respuesta para que sea legible en Discord
                    report = self.format_report(data)
                    await ctx.send(f'Información de VirusTotal para IP {ip}:\n{report}')
                else:
                    await ctx.send(f'No se pudo obtener información para la IP {ip}.')

    def format_report(self, data):
        report = []
        report.append(f"IP: {data.get('data', {}).get('id', 'N/A')}")
        attributes = data.get('data', {}).get('attributes', {})
        report.append(f"Reputación: {attributes.get('reputation', 'N/A')}")
        report.append(f"País: {attributes.get('country', 'N/A')}")
        report.append(f"Maliciosos detectados: {attributes.get('last_analysis_stats', {}).get('malicious', 'N/A')}")
        return "\n".join(report)

async def setup(bot):
    await bot.add_cog(AnalyzeIP(bot))
