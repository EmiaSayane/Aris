# Aris - Bot de Discord Modular

Aris es un bot de Discord con arquitectura modular para análisis de seguridad.

## Características

- 🔍 Análisis de direcciones IP con VirusTotal
- 🌐 Análisis de URLs con VirusTotal
- 🧩 Arquitectura modular y escalable
- ⚡ Carga automática de módulos
- 📦 Sistema de comandos, eventos y servicios separados

## Estructura del Proyecto

```
Aris/
├── main.py                     # Punto de entrada principal
├── requirements.txt            # Dependencias
├── .env                        # Variables de entorno (no incluido)
├── .env.example               # Ejemplo de configuración
├── config/
│   └── settings.py            # Configuración centralizada
└── src/
    ├── bot.py                 # Core del bot
    ├── modules/
    │   ├── commands/          # Módulos de comandos
    │   │   ├── analyze_ip.py
    │   │   ├── analyze_url.py
    │   │   └── help.py
    │   ├── events/            # Manejadores de eventos
    │   │   └── member_events.py
    │   ├── tasks/             # Tareas programadas
    │   └── services/          # Servicios externos
    │       └── virus_total.py
    └── utils/                 # Utilidades
```

## Instalación

1. Clona el repositorio:
```bash
git clone https://github.com/tu-usuario/Aris.git
cd Aris
```

2. Instala las dependencias:
```bash
pip install -r requirements.txt
```

3. Configura las variables de entorno:
```bash
cp .env.example .env
# Edita .env con tus credenciales
```

4. Ejecuta el bot:
```bash
python main.py
```

## Configuración

Crea un archivo `.env` en la raíz del proyecto con:

```env
DISCORD_TOKEN=tu_token_de_discord
VIRUSTOTAL_API_KEY=tu_api_key_de_virustotal
```

## Comandos Disponibles

- `!help` - Muestra la ayuda de comandos
- `!analyze <IP>` - Analiza una dirección IP
- `!analyze_url <URL>` - Analiza una URL

## Añadir Nuevos Módulos

### Comandos
Crea un archivo en `src/modules/commands/`:

```python
from discord.ext import commands

class MiComando(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def mi_comando(self, ctx):
        await ctx.send("¡Hola!")

async def setup(bot):
    await bot.add_cog(MiComando(bot))
```

### Eventos
Crea un archivo en `src/modules/events/`:

```python
from discord.ext import commands

class MisEventos(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_message(self, message):
        # Tu lógica aquí
        pass

async def setup(bot):
    await bot.add_cog(MisEventos(bot))
```

## Licencia

Este proyecto es de código abierto.
