import discord
from discord.ext import commands
import aiohttp
import random
from config.settings import TENOR_API_KEY


class Meme(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        # Lista de términos de búsqueda para obtener diferentes tipos de memes graciosos
        self.search_terms = [
            "funny meme",
            "hilarious",
            "lol",
            "comedy",
            "laugh",
            "humor",
            "funny cat",
            "funny dog",
            "epic fail",
            "wtf"
        ]

    @commands.command(name='meme', help='Obtiene un GIF gracioso aleatorio')
    async def meme(self, ctx):
        """
        Comando para obtener un GIF gracioso aleatorio de Tenor.
        Uso: !meme
        """
        try:
            # Seleccionar un término de búsqueda aleatorio
            search_term = random.choice(self.search_terms)

            # URL de la API de Tenor v2
            url = "https://tenor.googleapis.com/v2/search"

            # Parámetros de la petición
            params = {
                "q": search_term,
                "key": TENOR_API_KEY,
                "limit": 20,  # Obtener 20 resultados para tener más variedad
                "media_filter": "gif",
                "contentfilter": "medium",  # Filtro de contenido moderado
                "random": "true"  # Obtener resultados aleatorios
            }

            # Realizar la petición a la API de Tenor
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()

                        # Verificar si hay resultados
                        if data.get('results') and len(data['results']) > 0:
                            # Seleccionar un GIF aleatorio de los resultados
                            random_gif = random.choice(data['results'])

                            # Obtener la URL del GIF
                            gif_url = random_gif['media_formats']['gif']['url']

                            # Crear un embed para mostrar el GIF
                            embed = discord.Embed(
                                title="🎭 ¡Aquí está tu meme!",
                                color=discord.Color.random()
                            )
                            embed.set_image(url=gif_url)
                            embed.set_footer(text="Powered by Tenor")

                            await ctx.send(embed=embed)
                        else:
                            await ctx.send("❌ No se encontraron memes en este momento. ¡Intenta de nuevo!")

                    elif response.status == 401:
                        await ctx.send("❌ Error de autenticación con Tenor API. Verifica la API key.")

                    elif response.status == 429:
                        await ctx.send("❌ Se ha excedido el límite de peticiones. Intenta de nuevo más tarde.")

                    else:
                        await ctx.send(f"❌ Error al obtener el meme. Código de estado: {response.status}")

        except aiohttp.ClientError as e:
            await ctx.send(f"❌ Error de conexión: {str(e)}")

        except Exception as e:
            await ctx.send(f"❌ Error inesperado: {str(e)}")
            print(f"Error en comando meme: {e}")


async def setup(bot):
    await bot.add_cog(Meme(bot))
