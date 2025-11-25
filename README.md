# Aris - Bot de Discord Modular

**Aris** es un bot de Discord completo y modular con funcionalidades avanzadas de moderación, ciberseguridad, sistema social y mucho más.

## ✨ Características Principales

### 🛡️ Moderación Avanzada
- Comandos de moderación completos (warn, kick, ban, mute, etc.)
- Sistema de advertencias con acciones automáticas
- Auto-moderación (anti-spam, filtro de palabras, anti-link)
- Logs detallados de todas las acciones de moderación
- Control de slowmode y lockdown de canales

### 🔒 Ciberseguridad
- **Anti-Raid**: Detección automática de raids con activación de Beast Mode
- **Beast Mode**: Protección extrema contra ataques masivos
- Análisis de cuentas sospechosas
- Sistema de verificación para nuevos miembros
- Herramientas de análisis: hash, base64, DNS, IP lookup, URL check

### 📊 Sistema Social
- Sistema de niveles y experiencia (XP)
- Ranking de usuarios (leaderboard)
- Mensajes de bienvenida personalizables
- Sistema de roles automáticos
- Comandos de utilidad (avatar, serverinfo, userinfo, poll)

### 🎉 Entretenimiento
- Comandos divertidos (8ball, coinflip, dice, choose)
- Imágenes aleatorias de perros y gatos
- Chistes, datos curiosos y citas inspiracionales
- Piedra, papel o tijera

### ⚙️ Administración Completa
- Sistema de configuración fácil de usar
- Prefijos personalizables por servidor
- Múltiples canales configurables (logs, bienvenida, niveles)
- Opciones de seguridad activables/desactivables

## 📋 Requisitos

- Python 3.10 o superior
- Discord.py 2.3.0+
- SQLite (incluido) o PostgreSQL (opcional)

## 🚀 Instalación

### 1. Clonar el repositorio
```bash
git clone https://github.com/EmiaSayane/Aris.git
cd Aris
```

### 2. Crear entorno virtual (recomendado)
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno
```bash
cp .env.example .env
```

Edita el archivo `.env` y añade tu token de Discord:
```env
DISCORD_TOKEN=tu_token_aqui
OWNER_ID=tu_user_id
DEFAULT_PREFIX=!
```

### 5. Ejecutar el bot
```bash
python main.py
```

## ⚙️ Configuración

### Obtener el Token del Bot

1. Ve a [Discord Developer Portal](https://discord.com/developers/applications)
2. Crea una nueva aplicación
3. Ve a la sección "Bot"
4. Copia el token y pégalo en tu archivo `.env`

### Permisos Necesarios del Bot

El bot necesita los siguientes permisos en Discord:
- Gestionar mensajes
- Expulsar miembros
- Banear miembros
- Moderar miembros (timeout)
- Gestionar roles
- Gestionar canales
- Ver canales
- Enviar mensajes
- Crear invitaciones
- Ver logs de auditoría

**Enlace de invitación con permisos:**
```
https://discord.com/oauth2/authorize?client_id=TU_CLIENT_ID&permissions=1099511627895&scope=bot
```

## 📚 Uso Básico

### Configuración Inicial

Una vez que el bot esté en tu servidor, usa:
```
!setup
```

Esto te mostrará todos los comandos de configuración disponibles.

### Comandos Básicos de Configuración

```bash
# Cambiar prefijo
!prefix <nuevo_prefijo>

# Configurar canales
!setmodlog #canal         # Canal de logs de moderación
!setwelcome #canal        # Canal de bienvenidas
!setlevelchannel #canal   # Canal de anuncios de nivel

# Configurar seguridad
!config set antispam on/off
!config set antiraid on/off
!config set verification on/off

# Ver configuración actual
!config view
```

### Comandos de Moderación Comunes

```bash
!warn @usuario razón      # Advertir usuario
!kick @usuario razón      # Expulsar usuario
!ban @usuario [duración] razón  # Banear usuario
!mute @usuario 10m razón  # Mutear usuario
!purge 50                 # Eliminar mensajes
!lockdown                 # Bloquear canal
```

### Comandos de Ciberseguridad

```bash
!beastmode on/off         # Activar modo de protección extrema
!hash sha256 texto        # Calcular hash
!dns dominio.com          # Consulta DNS
!iplookup 8.8.8.8        # Geolocalización de IP
!urlcheck https://...     # Analizar URL
```

### Comandos Sociales

```bash
!level [@usuario]         # Ver nivel
!leaderboard              # Ver ranking
!avatar [@usuario]        # Ver avatar
!serverinfo               # Info del servidor
!poll pregunta | op1 | op2  # Crear encuesta
```

## 📖 Documentación Completa

Para ver la lista completa de comandos, consulta [COMMANDS.md](COMMANDS.md)

## 🗂️ Estructura del Proyecto

```
Aris/
├── main.py                 # Punto de entrada
├── requirements.txt        # Dependencias
├── .env.example           # Plantilla de variables de entorno
├── README.md              # Este archivo
├── COMMANDS.md            # Lista completa de comandos
│
├── cogs/                  # Módulos del bot
│   ├── moderation.py     # Moderación
│   ├── security.py       # Ciberseguridad
│   ├── social.py         # Sistema social
│   ├── admin.py          # Administración
│   └── fun.py            # Entretenimiento
│
├── utils/                 # Utilidades
│   ├── database.py       # Gestión de BD
│   ├── embed_builder.py  # Constructor de embeds
│   ├── checks.py         # Verificadores de permisos
│   ├── security_tools.py # Herramientas de seguridad
│   └── helpers.py        # Funciones auxiliares
│
├── database/              # Base de datos
│   ├── models.py         # Modelos de datos
│   └── migrations/       # Migraciones
│
├── config/                # Configuración
│   ├── settings.py       # Settings globales
│   └── bot_config.json   # Config por servidor
│
├── data/                  # Datos
│   ├── banned_words.json # Palabras prohibidas
│   └── trusted_domains.json  # Dominios confiables
│
└── logs/                  # Logs del bot
    ├── bot.log
    ├── access.log
    └── error.log
```

## 🔧 Variables de Entorno

Ver `.env.example` para todas las variables de entorno disponibles.

**Obligatorias:**
- `DISCORD_TOKEN` - Token del bot
- `OWNER_ID` - Tu Discord User ID

**Opcionales:**
- API keys para funcionalidades adicionales (VirusTotal, IPInfo, etc.)
- Configuración de seguridad personalizada
- Nivel de logging

## 🛠️ Desarrollo

### Añadir un Nuevo Comando

Los comandos se organizan en cogs. Para añadir un nuevo comando:

1. Abre el archivo del cog correspondiente en `cogs/`
2. Añade tu comando usando el decorador `@commands.command()`
3. El bot recargará automáticamente el cog (o usa `!reload <cog>`)

### Recargar un Cog (Solo Owner)

```bash
!reload moderation    # Recarga el cog de moderación
!load admin          # Carga un cog
!unload fun          # Descarga un cog
```

## 🐛 Solución de Problemas

### El bot no responde a comandos
- Verifica que el token sea correcto
- Asegúrate de que los intents estén habilitados en el Developer Portal
- Verifica que el prefijo sea correcto (`!config view`)

### Errores de base de datos
- Verifica que el directorio `data/` exista y tenga permisos de escritura
- Revisa los logs en `logs/bot.log`

### Errores de permisos
- Verifica que el bot tenga los permisos necesarios en Discord
- Asegúrate de que el rol del bot esté por encima de los roles que intenta gestionar

## 📝 Registro de Cambios

### v1.0.0 (2025-01-25)
- ✨ Lanzamiento inicial
- 🛡️ Sistema completo de moderación
- 🔒 Protección contra raids y spam
- 📊 Sistema de niveles y XP
- 🔧 Herramientas de ciberseguridad
- 🎉 Comandos de diversión

## 👥 Contribuir

Las contribuciones son bienvenidas! Por favor:

1. Fork el repositorio
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la licencia MIT. Ver archivo `LICENSE` para más detalles.

## 🤝 Soporte

Si tienes problemas o preguntas:

- Abre un [Issue](https://github.com/EmiaSayane/Aris/issues)
- Únete a nuestro [servidor de Discord](#)

## 📞 Contacto

- GitHub: [@EmiaSayane](https://github.com/EmiaSayane)

---

**⚠️ Disclaimer:** Este bot es para propósitos educativos y de uso personal. Úsalo de manera responsable y conforme a los Términos de Servicio de Discord.

---

Hecho con ❤️ por EmiaSayane
