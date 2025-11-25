"""
Módulo de Diversión - Comandos entretenidos
"""

import discord
from discord.ext import commands
import random
import aiohttp
import logging

from utils.embed_builder import EmbedBuilder

logger = logging.getLogger(__name__)


class Fun(commands.Cog):
    """Comandos de entretenimiento y diversión."""

    def __init__(self, bot):
        self.bot = bot

        # Respuestas para 8ball
        self.eight_ball_responses = [
            "Es cierto.",
            "Es decididamente así.",
            "Sin duda.",
            "Sí definitivamente.",
            "Puedes confiar en ello.",
            "Como yo lo veo, sí.",
            "Muy probable.",
            "Perspectiva buena.",
            "Sí.",
            "Las señales apuntan a que sí.",
            "Respuesta confusa, intenta de nuevo.",
            "Pregunta de nuevo más tarde.",
            "Mejor no decirte ahora.",
            "No puedo predecir ahora.",
            "Concéntrate y pregunta de nuevo.",
            "No cuentes con ello.",
            "Mi respuesta es no.",
            "Mis fuentes dicen que no.",
            "Las perspectivas no son muy buenas.",
            "Muy dudoso."
        ]

    @commands.command(name="8ball")
    async def eight_ball(self, ctx, *, question: str):
        """
        Pregunta a la bola 8 mágica.
        Uso: !8ball <pregunta>
        """
        response = random.choice(self.eight_ball_responses)

        embed = discord.Embed(
            title="🎱 Bola 8 Mágica",
            color=discord.Color.purple()
        )
        embed.add_field(name="Pregunta", value=question, inline=False)
        embed.add_field(name="Respuesta", value=response, inline=False)

        await ctx.send(embed=embed)

    @commands.command(name="coinflip", aliases=["flip", "coin"])
    async def coin_flip(self, ctx):
        """
        Lanza una moneda.
        Uso: !coinflip
        """
        result = random.choice(["Cara", "Cruz"])
        emoji = "🪙"

        embed = discord.Embed(
            title=f"{emoji} Lanzamiento de Moneda",
            description=f"**Resultado:** {result}",
            color=discord.Color.gold()
        )

        await ctx.send(embed=embed)

    @commands.command(name="dice", aliases=["roll"])
    async def roll_dice(self, ctx, sides: int = 6):
        """
        Lanza un dado.
        Uso: !dice [lados]
        """
        if sides < 2 or sides > 100:
            return await ctx.send("❌ El dado debe tener entre 2 y 100 lados.")

        result = random.randint(1, sides)

        embed = discord.Embed(
            title="🎲 Lanzamiento de Dado",
            description=f"Dado de **{sides}** lados\n\n**Resultado:** {result}",
            color=discord.Color.blue()
        )

        await ctx.send(embed=embed)

    @commands.command(name="choose")
    async def choose_option(self, ctx, *, options: str):
        """
        Elige una opción aleatoria.
        Uso: !choose <opción1> | <opción2> | ...
        """
        choices = [choice.strip() for choice in options.split('|')]

        if len(choices) < 2:
            return await ctx.send("❌ Proporciona al menos 2 opciones separadas por `|`")

        chosen = random.choice(choices)

        embed = discord.Embed(
            title="🤔 Elección Aleatoria",
            description=f"He elegido: **{chosen}**",
            color=discord.Color.green()
        )

        await ctx.send(embed=embed)

    @commands.command(name="dog")
    async def random_dog(self, ctx):
        """
        Muestra una imagen aleatoria de perro.
        Uso: !dog
        """
        url = "https://dog.ceo/api/breeds/image/random"

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        dog_url = data.get('message')

                        embed = discord.Embed(
                            title="🐕 Perro Aleatorio",
                            color=discord.Color.orange()
                        )
                        embed.set_image(url=dog_url)
                        embed.set_footer(text="Powered by dog.ceo")

                        await ctx.send(embed=embed)
                    else:
                        await ctx.send("❌ No se pudo obtener una imagen de perro.")
        except Exception as e:
            await ctx.send(f"❌ Error: {e}")

    @commands.command(name="cat")
    async def random_cat(self, ctx):
        """
        Muestra una imagen aleatoria de gato.
        Uso: !cat
        """
        url = "https://api.thecatapi.com/v1/images/search"

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        cat_url = data[0].get('url')

                        embed = discord.Embed(
                            title="🐱 Gato Aleatorio",
                            color=discord.Color.purple()
                        )
                        embed.set_image(url=cat_url)
                        embed.set_footer(text="Powered by thecatapi.com")

                        await ctx.send(embed=embed)
                    else:
                        await ctx.send("❌ No se pudo obtener una imagen de gato.")
        except Exception as e:
            await ctx.send(f"❌ Error: {e}")

    @commands.command(name="joke")
    async def random_joke(self, ctx):
        """
        Cuenta un chiste aleatorio (en inglés).
        Uso: !joke
        """
        url = "https://official-joke-api.appspot.com/random_joke"

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        setup = data.get('setup')
                        punchline = data.get('punchline')

                        embed = discord.Embed(
                            title="😂 Chiste Aleatorio",
                            description=f"**{setup}**\n\n||{punchline}||",
                            color=discord.Color.gold()
                        )

                        await ctx.send(embed=embed)
                    else:
                        await ctx.send("❌ No se pudo obtener un chiste.")
        except Exception as e:
            await ctx.send(f"❌ Error: {e}")

    @commands.command(name="fact")
    async def random_fact(self, ctx):
        """
        Muestra un dato curioso aleatorio.
        Uso: !fact
        """
        url = "https://uselessfacts.jsph.pl/random.json?language=en"

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        fact = data.get('text')

                        embed = discord.Embed(
                            title="💡 Dato Curioso",
                            description=fact,
                            color=discord.Color.blue()
                        )

                        await ctx.send(embed=embed)
                    else:
                        await ctx.send("❌ No se pudo obtener un dato curioso.")
        except Exception as e:
            await ctx.send(f"❌ Error: {e}")

    @commands.command(name="quote")
    async def random_quote(self, ctx):
        """
        Muestra una cita inspiracional aleatoria.
        Uso: !quote
        """
        url = "https://zenquotes.io/api/random"

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        quote = data[0].get('q')
                        author = data[0].get('a')

                        embed = discord.Embed(
                            title="✨ Cita Inspiracional",
                            description=f"*\"{quote}\"*\n\n— {author}",
                            color=discord.Color.purple()
                        )

                        await ctx.send(embed=embed)
                    else:
                        await ctx.send("❌ No se pudo obtener una cita.")
        except Exception as e:
            await ctx.send(f"❌ Error: {e}")

    @commands.command(name="rps")
    async def rock_paper_scissors(self, ctx, choice: str):
        """
        Juega piedra, papel o tijera contra el bot.
        Uso: !rps <rock/paper/scissors>
        """
        choices = {
            'rock': '🪨 Piedra',
            'paper': '📄 Papel',
            'scissors': '✂️ Tijera',
            'piedra': '🪨 Piedra',
            'papel': '📄 Papel',
            'tijera': '✂️ Tijera'
        }

        choice = choice.lower()

        if choice not in choices:
            return await ctx.send("❌ Elige: rock/paper/scissors (o piedra/papel/tijera)")

        # Normalizar a inglés
        choice_map = {
            'piedra': 'rock',
            'papel': 'paper',
            'tijera': 'scissors'
        }
        user_choice = choice_map.get(choice, choice)

        bot_choice = random.choice(['rock', 'paper', 'scissors'])

        # Determinar ganador
        if user_choice == bot_choice:
            result = "¡Empate!"
            color = discord.Color.yellow()
        elif (user_choice == 'rock' and bot_choice == 'scissors') or \
             (user_choice == 'paper' and bot_choice == 'rock') or \
             (user_choice == 'scissors' and bot_choice == 'paper'):
            result = "¡Ganaste! 🎉"
            color = discord.Color.green()
        else:
            result = "¡Perdiste! 😢"
            color = discord.Color.red()

        embed = discord.Embed(
            title="🎮 Piedra, Papel o Tijera",
            color=color
        )
        embed.add_field(name="Tu elección", value=choices[choice], inline=True)
        embed.add_field(name="Mi elección", value=choices[bot_choice], inline=True)
        embed.add_field(name="Resultado", value=result, inline=False)

        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Fun(bot))
