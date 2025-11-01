"""
Aris - Bot de Discord Modular
Punto de entrada principal del bot
"""

import asyncio
import sys
from pathlib import Path

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent))

from src.bot import ArisBot
from config.settings import DISCORD_TOKEN


async def main():
    """Función principal para iniciar el bot"""
    bot = ArisBot()

    try:
        await bot.start(DISCORD_TOKEN)
    except KeyboardInterrupt:
        print("\n🛑 Bot detenido por el usuario")
    except Exception as e:
        print(f"❌ Error fatal: {e}")
    finally:
        if not bot.is_closed():
            await bot.close()


if __name__ == "__main__":
    print("🚀 Iniciando Aris Bot...")
    asyncio.run(main())
