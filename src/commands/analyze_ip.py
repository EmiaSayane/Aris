import discord
from discord.ext import commands
import aiohttp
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
                    # Formatear la respuesta usando un embed
                    embed = self.format_embed(data, ip)
                    await ctx.send(embed=embed)
                else:
                    await ctx.send(f'No se pudo obtener información para la IP {ip}.')

    def format_embed(self, data, ip):
        attributes = data.get('data', {}).get('attributes', {})
        last_analysis_stats = attributes.get('last_analysis_stats', {})
        resolutions = attributes.get('resolutions', [])
        categories = attributes.get('categories', {})

        domain = resolutions[0].get('hostname') if resolutions else 'N/A'
        categories_str = ', '.join(categories) if categories else 'N/A'

        # Generar recomendaciones basadas en los datos obtenidos
        recommendations = self.generate_recommendations(attributes, last_analysis_stats)

        embed = discord.Embed(title=f'Análisis de IP: {ip}', color=0x8673A1)
        embed.add_field(name='IP', value=ip, inline=False)
        #embed.add_field(name='Dominio', value=domain, inline=False)
        embed.add_field(name='Operador ASN', value=attributes.get('as_owner', 'N/A'), inline=False)
        embed.add_field(name='Reputación', value=attributes.get('reputation', 'N/A'), inline=False)
        embed.add_field(name='País', value=attributes.get('country', 'N/A'), inline=False)
        embed.add_field(name='Maliciosos detectados', value=last_analysis_stats.get('malicious', 'N/A'), inline=False)
        #embed.add_field(name='Categorías', value=categories_str, inline=False)
        embed.add_field(name='Sospechosos detectados', value=last_analysis_stats.get('suspicious', 'N/A'), inline=False)
        embed.add_field(name='Recomendaciones', value=recommendations, inline=False)

        return embed

    def generate_recommendations(self, attributes, last_analysis_stats):
        recommendations = []
        reputation = attributes.get('reputation', 0)
        malicious = last_analysis_stats.get('malicious', 0)
        phishing = last_analysis_stats.get('phishing', 0)
        suspicious = last_analysis_stats.get('suspicious', 0)

        if reputation < 0:
            recommendations.append("Advertencia: La IP tiene una reputación negativa.")
        if malicious > 0:
            recommendations.append(f"Maliciosos detectados: {malicious}. Es posible que esta IP esté asociada con actividad maliciosa.")
        if phishing > 0:
            recommendations.append(f"Phishing detectado: {phishing}. Ten cuidado con posibles intentos de phishing.")
        if suspicious > 0:
            recommendations.append(f"Sospechosos detectados: {suspicious}. Hay actividades sospechosas asociadas con esta IP.")

        if not recommendations:
            recommendations.append("No se encontraron amenazas significativas para esta IP.")

        return "\n".join(recommendations)

async def setup(bot):
    await bot.add_cog(AnalyzeIP(bot))
