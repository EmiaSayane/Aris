"""
Eventos relacionados con miembros del servidor
"""

import discord
from discord.ext import commands


class MemberEvents(commands.Cog):
    """Manejador de eventos de miembros"""

    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        """Se ejecuta cuando un miembro se une al servidor"""
        # Buscar un canal de bienvenida (puedes configurar esto)
        channel = discord.utils.get(member.guild.text_channels, name='bienvenida')

        if channel:
            embed = discord.Embed(
                title="¡Bienvenido!",
                description=f"¡Hola {member.mention}! Bienvenido a **{member.guild.name}**",
                color=0x00FF00
            )
            embed.set_thumbnail(url=member.avatar.url if member.avatar else member.default_avatar.url)
            await channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member):
        """Se ejecuta cuando un miembro abandona el servidor"""
        channel = discord.utils.get(member.guild.text_channels, name='despedidas')

        if channel:
            await channel.send(f"👋 **{member.name}** ha abandonado el servidor.")


async def setup(bot):
    await bot.add_cog(MemberEvents(bot))
