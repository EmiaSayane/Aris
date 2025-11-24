# Aris - Bot de Discord

Aris es un bot de Discord multifuncional con capacidades de análisis de seguridad y entretenimiento.

## Características

### Comandos de Seguridad
- **!analyze <ip>** - Analiza una dirección IP usando VirusTotal
- **!analyze_url <url>** - Analiza una URL usando VirusTotal

### Comandos de Entretenimiento
- **!meme** - Obtiene un GIF gracioso aleatorio de Tenor

### Otros Comandos
- **!custom_help** - Muestra información de ayuda

## Requisitos

- Python 3.8 o superior
- Cuenta de Discord Developer con un bot creado
- API Key de VirusTotal (para comandos de análisis)
- API Key de Tenor (para comando de memes)

## Instalación

1. Clona el repositorio:
```bash
git clone <url-del-repositorio>
cd Aris
```

2. Instala las dependencias:
```bash
pip install -r requirements.txt
```

3. Crea un archivo `.env` en la raíz del proyecto (puedes usar `.env.example` como referencia):
```bash
cp .env.example .env
```

4. Edita el archivo `.env` y agrega tus credenciales:
```env
DISCORD_TOKEN=tu_token_de_discord
VIRUSTOTAL_API_KEY=tu_api_key_de_virustotal
TENOR_API_KEY=tu_api_key_de_tenor
```

### Cómo obtener las API Keys:

- **Discord Token**: Ve a [Discord Developer Portal](https://discord.com/developers/applications), crea una aplicación, ve a la sección Bot y copia el token.
- **VirusTotal API Key**: Regístrate en [VirusTotal](https://www.virustotal.com/) y obtén tu API key desde [My API Key](https://www.virustotal.com/gui/my-apikey).
- **Tenor API Key**: Obtén una API key gratuita desde [Google Cloud Console](https://console.cloud.google.com/apis/credentials) habilitando la Tenor API v2, o visita [Tenor GIF API](https://tenor.com/gifapi/documentation).

## Uso

Ejecuta el bot con:
```bash
python src/main.py
```

El bot se conectará a Discord y estará listo para responder a comandos con el prefijo `!`.

## Estructura del Proyecto

```
Aris/
├── config/
│   └── settings.py          # Configuración y variables de entorno
├── src/
│   ├── main.py             # Punto de entrada del bot
│   ├── commands/           # Módulos de comandos
│   │   ├── analyze_ip.py   # Comando de análisis de IP
│   │   ├── analyze_url.py  # Comando de análisis de URL
│   │   ├── help.py         # Comando de ayuda
│   │   └── meme.py         # Comando de memes
│   └── utils/              # Utilidades y helpers
│       └── virus_total.py  # Helper de VirusTotal
├── requirements.txt        # Dependencias de Python
└── .env                    # Variables de entorno (no incluido en git)
```

## Contribuir

Las contribuciones son bienvenidas. Por favor, abre un issue o pull request para sugerencias o mejoras.

## Licencia

Este proyecto es de código abierto y está disponible bajo una licencia permisiva.
