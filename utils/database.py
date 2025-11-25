"""
Gestión de base de datos con SQLAlchemy async.
Proporciona funciones para inicializar y operar la base de datos.
"""

import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
from database.models import Base, ServerConfig, UserWarnings, ModActions, UserLevels
from database.models import SecurityEvents, RaidProtection, CustomCommands, LevelRoles
from database.models import ReactionRoles, Tickets, TempActions, Reminders
import logging

logger = logging.getLogger(__name__)

# URL de la base de datos desde variables de entorno
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///data/bot.db")

# Motor de base de datos async
engine = None
AsyncSessionLocal = None


async def init_db():
    """Inicializa la base de datos y crea todas las tablas."""
    global engine, AsyncSessionLocal

    try:
        # Crear el motor async
        engine = create_async_engine(
            DATABASE_URL,
            echo=False,  # Cambiar a True para debug SQL
            future=True
        )

        # Crear sessionmaker async
        AsyncSessionLocal = async_sessionmaker(
            engine,
            class_=AsyncSession,
            expire_on_commit=False
        )

        # Crear todas las tablas
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

        logger.info("✅ Base de datos inicializada correctamente")
        return True

    except Exception as e:
        logger.error(f"❌ Error al inicializar la base de datos: {e}")
        return False


async def get_session():
    """Obtiene una sesión de base de datos."""
    async with AsyncSessionLocal() as session:
        yield session


async def get_server_config(guild_id: int):
    """
    Obtiene la configuración de un servidor.
    Si no existe, crea una configuración por defecto.
    """
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(ServerConfig).where(ServerConfig.guild_id == guild_id)
        )
        config = result.scalar_one_or_none()

        if not config:
            # Crear configuración por defecto
            config = ServerConfig(guild_id=guild_id)
            session.add(config)
            await session.commit()
            await session.refresh(config)
            logger.info(f"✨ Creada configuración por defecto para servidor {guild_id}")

        return config


async def update_server_config(guild_id: int, **kwargs):
    """Actualiza la configuración de un servidor."""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(ServerConfig).where(ServerConfig.guild_id == guild_id)
        )
        config = result.scalar_one_or_none()

        if not config:
            config = ServerConfig(guild_id=guild_id)
            session.add(config)

        # Actualizar campos
        for key, value in kwargs.items():
            if hasattr(config, key):
                setattr(config, key, value)

        await session.commit()
        logger.info(f"📝 Actualizada configuración del servidor {guild_id}")
        return config


async def add_warning(guild_id: int, user_id: int, moderator_id: int, reason: str):
    """Añade una advertencia a un usuario."""
    async with AsyncSessionLocal() as session:
        warning = UserWarnings(
            guild_id=guild_id,
            user_id=user_id,
            moderator_id=moderator_id,
            reason=reason
        )
        session.add(warning)
        await session.commit()

        # También registrar en ModActions
        case_number = await get_next_case_number(guild_id)
        mod_action = ModActions(
            guild_id=guild_id,
            user_id=user_id,
            moderator_id=moderator_id,
            action_type="warn",
            reason=reason,
            case_number=case_number
        )
        session.add(mod_action)
        await session.commit()

        return warning


async def get_user_warnings(guild_id: int, user_id: int, active_only: bool = True):
    """Obtiene las advertencias de un usuario."""
    async with AsyncSessionLocal() as session:
        query = select(UserWarnings).where(
            UserWarnings.guild_id == guild_id,
            UserWarnings.user_id == user_id
        )

        if active_only:
            query = query.where(UserWarnings.active == True)

        result = await session.execute(query)
        return result.scalars().all()


async def clear_user_warnings(guild_id: int, user_id: int):
    """Limpia todas las advertencias activas de un usuario."""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(UserWarnings).where(
                UserWarnings.guild_id == guild_id,
                UserWarnings.user_id == user_id,
                UserWarnings.active == True
            )
        )
        warnings = result.scalars().all()

        for warning in warnings:
            warning.active = False

        await session.commit()
        return len(warnings)


async def log_mod_action(guild_id: int, user_id: int, moderator_id: int,
                        action_type: str, reason: str, duration: int = None):
    """Registra una acción de moderación."""
    async with AsyncSessionLocal() as session:
        case_number = await get_next_case_number(guild_id)

        mod_action = ModActions(
            guild_id=guild_id,
            user_id=user_id,
            moderator_id=moderator_id,
            action_type=action_type,
            reason=reason,
            duration=duration,
            case_number=case_number
        )
        session.add(mod_action)
        await session.commit()
        return mod_action


async def get_next_case_number(guild_id: int) -> int:
    """Obtiene el siguiente número de caso para un servidor."""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(ModActions).where(
                ModActions.guild_id == guild_id
            ).order_by(ModActions.case_number.desc()).limit(1)
        )
        last_action = result.scalar_one_or_none()

        if last_action:
            return last_action.case_number + 1
        return 1


async def add_security_event(guild_id: int, event_type: str, severity: str,
                             user_id: int = None, details: dict = None):
    """Registra un evento de seguridad."""
    async with AsyncSessionLocal() as session:
        event = SecurityEvents(
            guild_id=guild_id,
            event_type=event_type,
            user_id=user_id,
            details=details,
            severity=severity
        )
        session.add(event)
        await session.commit()
        return event


async def get_or_create_raid_protection(guild_id: int):
    """Obtiene o crea el registro de protección contra raids."""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(RaidProtection).where(RaidProtection.guild_id == guild_id)
        )
        raid_protection = result.scalar_one_or_none()

        if not raid_protection:
            raid_protection = RaidProtection(guild_id=guild_id)
            session.add(raid_protection)
            await session.commit()
            await session.refresh(raid_protection)

        return raid_protection


async def update_user_xp(guild_id: int, user_id: int, xp_gain: int):
    """Actualiza la experiencia de un usuario y calcula nivel."""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(UserLevels).where(
                UserLevels.guild_id == guild_id,
                UserLevels.user_id == user_id
            )
        )
        user_level = result.scalar_one_or_none()

        if not user_level:
            user_level = UserLevels(guild_id=guild_id, user_id=user_id)
            session.add(user_level)

        old_level = user_level.level
        user_level.xp += xp_gain
        user_level.messages_sent += 1

        # Calcular nuevo nivel (XP necesario = nivel * 100)
        new_level = user_level.xp // 100
        user_level.level = new_level

        await session.commit()

        # Retornar True si subió de nivel
        leveled_up = new_level > old_level
        return leveled_up, new_level


async def get_user_level(guild_id: int, user_id: int):
    """Obtiene los datos de nivel de un usuario."""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(UserLevels).where(
                UserLevels.guild_id == guild_id,
                UserLevels.user_id == user_id
            )
        )
        return result.scalar_one_or_none()


async def get_leaderboard(guild_id: int, limit: int = 10):
    """Obtiene el leaderboard de XP del servidor."""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(UserLevels).where(
                UserLevels.guild_id == guild_id
            ).order_by(UserLevels.xp.desc()).limit(limit)
        )
        return result.scalars().all()


async def close_db():
    """Cierra la conexión de base de datos."""
    global engine
    if engine:
        await engine.dispose()
        logger.info("🔒 Conexión de base de datos cerrada")
