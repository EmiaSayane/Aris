# 📖 Lista Completa de Comandos - Aris Bot

## Índice
- [Moderación](#-moderación)
- [Ciberseguridad](#-ciberseguridad)
- [Social](#-social)
- [Administración](#-administración)
- [Diversión](#-diversión)
- [Owner Only](#-owner-only)

---

## 🛡️ Moderación

### `!warn <@usuario> <razón>`
Advierte a un usuario y registra la advertencia.
- **Permisos:** Moderate Members
- **Ejemplo:** `!warn @usuario Spam en el chat`

### `!kick <@usuario> [razón]`
Expulsa a un usuario del servidor.
- **Permisos:** Kick Members
- **Ejemplo:** `!kick @usuario Violación de reglas`

### `!ban <@usuario> [duración] [razón]`
Banea a un usuario del servidor. Puede ser temporal.
- **Permisos:** Ban Members
- **Ejemplo:** `!ban @usuario 7d Spam repetido`
- **Duraciones:** 10s, 5m, 2h, 1d, 7d, etc.

### `!unban <user_id> [razón]`
Desbanea a un usuario por su ID.
- **Permisos:** Ban Members
- **Ejemplo:** `!unban 123456789012345678 Apelación aceptada`

### `!mute <@usuario> <duración> [razón]`
Silencia a un usuario usando timeout de Discord.
- **Permisos:** Moderate Members
- **Ejemplo:** `!mute @usuario 10m Flood`
- **Duración máxima:** 28 días

### `!unmute <@usuario> [razón]`
Quita el mute a un usuario.
- **Permisos:** Moderate Members
- **Ejemplo:** `!unmute @usuario Tiempo cumplido`

### `!warns <@usuario>`
Muestra todas las advertencias activas de un usuario.
- **Permisos:** Moderate Members
- **Ejemplo:** `!warns @usuario`

### `!clearwarns <@usuario>`
Limpia todas las advertencias de un usuario.
- **Permisos:** Moderate Members
- **Ejemplo:** `!clearwarns @usuario`

### `!purge <cantidad> [@usuario]`
Elimina mensajes del canal actual.
- **Permisos:** Manage Messages
- **Ejemplo:** `!purge 50` o `!purge 20 @usuario`
- **Límite:** 1-100 mensajes

### `!slowmode <segundos>`
Activa el modo lento en el canal.
- **Permisos:** Manage Channels
- **Ejemplo:** `!slowmode 10` (0 para desactivar)
- **Máximo:** 21600 segundos (6 horas)

### `!lockdown [#canal]`
Bloquea un canal quitando permisos de enviar mensajes.
- **Permisos:** Manage Channels
- **Ejemplo:** `!lockdown` o `!lockdown #general`

### `!unlock [#canal]`
Desbloquea un canal previamente bloqueado.
- **Permisos:** Manage Channels
- **Ejemplo:** `!unlock` o `!unlock #general`

---

## 🔒 Ciberseguridad

### `!beastmode <on/off>`
Activa o desactiva el Beast Mode (protección extrema contra raids).
- **Permisos:** Administrator
- **Ejemplo:** `!beastmode on`
- **Efectos:** Slowmode, verificación obligatoria, kickeo de cuentas sospechosas

### `!hash <tipo> <texto>`
Calcula el hash de un texto.
- **Tipos:** md5, sha1, sha256, sha512
- **Ejemplo:** `!hash sha256 password123`

### `!base64 <encode/decode> <texto>`
Codifica o decodifica texto en base64.
- **Ejemplo:** `!base64 encode Hola Mundo`

### `!dns <dominio>`
Realiza una consulta DNS completa de un dominio.
- **Ejemplo:** `!dns google.com`
- **Info:** A, AAAA, MX, NS, TXT records

### `!iplookup <ip>`
Geolocaliza una dirección IP.
- **Ejemplo:** `!iplookup 8.8.8.8`
- **Info:** País, ciudad, ISP, coordenadas

### `!urlcheck <url>`
Analiza una URL para detectar posibles amenazas.
- **Ejemplo:** `!urlcheck https://example.com`
- **Verifica:** HTTPS, caracteres cirílicos, redirects

### `!userinfo [@usuario]`
Muestra información detallada de un usuario + análisis de seguridad.
- **Ejemplo:** `!userinfo @usuario`
- **Info:** Cuenta creada, roles, permisos, análisis de sospecha

---

## 📊 Social

### `!level [@usuario]`
Muestra el nivel y XP de un usuario.
- **Aliases:** `!lvl`, `!rank`
- **Ejemplo:** `!level` o `!level @usuario`

### `!leaderboard [página]`
Muestra el ranking de niveles del servidor (Top 10).
- **Aliases:** `!lb`, `!top`
- **Ejemplo:** `!leaderboard` o `!leaderboard 2`

### `!poll <pregunta> | <opción1> | <opción2> | ...`
Crea una encuesta con reacciones.
- **Ejemplo:** `!poll ¿Qué prefieres? | Pizza | Hamburguesa | Tacos`
- **Límite:** 10 opciones

### `!avatar [@usuario]`
Muestra el avatar de un usuario en alta resolución.
- **Aliases:** `!av`, `!pfp`
- **Ejemplo:** `!avatar @usuario`

### `!serverinfo`
Muestra información completa del servidor.
- **Aliases:** `!si`
- **Info:** Miembros, canales, roles, boosts, etc.

---

## ⚙️ Administración

### `!setup`
Muestra el asistente de configuración del bot.
- **Permisos:** Administrator
- **Uso:** `!setup`

### `!config view`
Muestra la configuración actual del servidor.
- **Permisos:** Administrator
- **Uso:** `!config view`

### `!config set <setting> <value>`
Modifica una configuración del servidor.
- **Permisos:** Administrator
- **Settings disponibles:**
  - `prefix` - Prefijo de comandos
  - `antispam` - on/off
  - `antiraid` - on/off
  - `verification` - on/off
  - `welcomedm` - on/off
- **Ejemplo:** `!config set antispam on`

### `!prefix <nuevo_prefijo>`
Cambia el prefijo de comandos del servidor.
- **Permisos:** Administrator
- **Ejemplo:** `!prefix ?`

### `!setmodlog <#canal>`
Configura el canal de logs de moderación.
- **Permisos:** Administrator
- **Ejemplo:** `!setmodlog #mod-logs`

### `!setwelcome <#canal>`
Configura el canal de mensajes de bienvenida.
- **Permisos:** Administrator
- **Ejemplo:** `!setwelcome #bienvenidas`

### `!setlevelchannel <#canal>`
Configura el canal para anuncios de nivel.
- **Permisos:** Administrator
- **Ejemplo:** `!setlevelchannel #niveles`

### `!welcomemessage <mensaje>`
Configura el mensaje de bienvenida personalizado.
- **Permisos:** Administrator
- **Variables:** `{user}`, `{username}`, `{server}`, `{membercount}`
- **Ejemplo:** `!welcomemessage ¡Bienvenido {user} a {server}!`

### `!welcometest`
Prueba el mensaje de bienvenida configurado.
- **Permisos:** Administrator
- **Uso:** `!welcometest`

### `!welcomedm <on/off>`
Activa o desactiva el DM de bienvenida.
- **Permisos:** Administrator
- **Ejemplo:** `!welcomedm on`

### `!autorole <@rol>`
Configura un rol que se asigna automáticamente al unirse.
- **Permisos:** Administrator
- **Ejemplo:** `!autorole @Miembro`

---

## 🎉 Diversión

### `!8ball <pregunta>`
Pregunta a la bola 8 mágica.
- **Ejemplo:** `!8ball ¿Lloverá mañana?`

### `!coinflip`
Lanza una moneda.
- **Aliases:** `!flip`, `!coin`
- **Resultado:** Cara o Cruz

### `!dice [lados]`
Lanza un dado.
- **Aliases:** `!roll`
- **Ejemplo:** `!dice` (6 lados) o `!dice 20`
- **Límite:** 2-100 lados

### `!choose <opción1> | <opción2> | ...`
Elige una opción aleatoria.
- **Ejemplo:** `!choose Pizza | Hamburguesa | Tacos`

### `!dog`
Muestra una imagen aleatoria de perro.
- **API:** dog.ceo

### `!cat`
Muestra una imagen aleatoria de gato.
- **API:** thecatapi.com

### `!joke`
Cuenta un chiste aleatorio (en inglés).
- **API:** official-joke-api

### `!fact`
Muestra un dato curioso aleatorio.
- **API:** uselessfacts

### `!quote`
Muestra una cita inspiracional aleatoria.
- **API:** zenquotes

### `!rps <rock/paper/scissors>`
Juega piedra, papel o tijera contra el bot.
- **Ejemplo:** `!rps rock` o `!rps piedra`
- **Opciones:** rock/paper/scissors o piedra/papel/tijera

---

## 👑 Owner Only

Estos comandos solo pueden ser ejecutados por el dueño del bot.

### `!reload <cog>`
Recarga un módulo del bot.
- **Ejemplo:** `!reload moderation`

### `!load <cog>`
Carga un módulo del bot.
- **Ejemplo:** `!load admin`

### `!unload <cog>`
Descarga un módulo del bot.
- **Ejemplo:** `!unload fun`

### `!shutdown`
Apaga el bot completamente.
- **Uso:** `!shutdown`

---

## 📝 Notas Importantes

### Formatos de Tiempo
Muchos comandos aceptan duraciones. Usa estos formatos:
- `s` - segundos (ej: `30s`)
- `m` - minutos (ej: `10m`)
- `h` - horas (ej: `2h`)
- `d` - días (ej: `7d`)

### Permisos
- Los comandos verifican tanto permisos del usuario como del bot
- El bot no puede moderar usuarios con roles superiores al suyo
- Algunos comandos requieren permisos específicos de Discord

### Menciones
Para mencionar usuarios, puedes usar:
- Mención directa: `@Usuario`
- ID del usuario: `123456789012345678`
- Nombre de usuario (sin espacios)

### Ayuda Adicional
- Usa `!help <comando>` para ver ayuda específica de un comando
- El prefijo puede ser diferente según la configuración del servidor
- Algunos comandos tienen aliases (nombres alternativos)

---

**Última actualización:** 2025-01-25
**Versión del bot:** 1.0.0

Para más información, visita el [README.md](README.md)
