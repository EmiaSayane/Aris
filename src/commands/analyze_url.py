import discord
from discord.ext import commands
import aiohttp
import base64
from config.settings import VIRUSTOTAL_API_KEY

class AnalyzeURL(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def analyze_url(self, ctx, url: str):
        api_url = 'https://www.virustotal.com/api/v3/urls'
        headers = {
            'x-apikey': VIRUSTOTAL_API_KEY,
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        # Convertir la URL a una cadena codificada en base64 como lo requiere VirusTotal
        encoded_url = base64.urlsafe_b64encode(url.encode()).decode().strip("=")
        data = f"url={url}"
        async with aiohttp.ClientSession() as session:
            async with session.post(api_url, headers=headers, data=data) as response:
                if response.status == 200:
                    data = await response.json()
                    analysis_id = data.get('data', {}).get('id')
                    await ctx.send(f'URL enviada para análisis, ID de análisis: {analysis_id}')
                    
                    # Esperar unos segundos para permitir que el análisis se complete
                    import asyncio
                    await asyncio.sleep(5)

                    # Obtener el reporte de análisis usando el url_id
                    report_url = f'https://www.virustotal.com/api/v3/urls/{encoded_url}'
                    async with session.get(report_url, headers=headers) as report_response:
                        if report_response.status == 200:
                            report_data = await report_response.json()
                            embed = self.format_embed(report_data, url)
                            await ctx.send(embed=embed)
                        else:
                            error_message = await report_response.text()
                            await ctx.send(f'No se pudo obtener el reporte de análisis para la URL {url}. Error: {error_message}')
                else:
                    error_message = await response.text()
                    await ctx.send(f'No se pudo enviar la URL para análisis. Error: {error_message}')

    def format_embed(self, data, url):
        attributes = data.get('data', {}).get('attributes', {})
        last_analysis_stats = attributes.get('last_analysis_stats', {})
        categories = attributes.get('categories', {})

        categories_str = ', '.join(categories.values()) if categories else 'N/A'
        
        embed = discord.Embed(title=f'Análisis de URL: {url}', color=0x8673A1)
        embed.add_field(name='URL', value=url, inline=False)
        embed.add_field(name='Reputación', value=attributes.get('reputation', 'N/A'), inline=False)
        embed.add_field(name='Categorías', value=categories_str, inline=False)
        embed.add_field(name='Maliciosos detectados', value=last_analysis_stats.get('malicious', 'N/A'), inline=False)
        embed.add_field(name='Sospechosos detectados', value=last_analysis_stats.get('suspicious', 'N/A'), inline=False)
        embed.add_field(name='Seguros detectados', value=last_analysis_stats.get('harmless', 'N/A'), inline=False)
        embed.add_field(name='No detectados', value=last_analysis_stats.get('undetected', 'N/A'), inline=False)

        return embed

async def setup(bot):
    await bot.add_cog(AnalyzeURL(bot))
