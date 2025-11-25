"""
Modelos de base de datos para el bot de Discord.
Utiliza SQLAlchemy con soporte async para todas las operaciones.
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON, ForeignKey, BigInteger, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from datetime import datetime

Base = declarative_base()


class ServerConfig(Base):
    """Configuración por servidor."""
    __tablename__ = 'server_config'

    guild_id = Column(BigInteger, primary_key=True)
    prefix = Column(String(10), default="!", nullable=False)
    mod_log_channel_id = Column(BigInteger, nullable=True)
    welcome_channel_id = Column(BigInteger, nullable=True)
    verification_channel_id = Column(BigInteger, nullable=True)
    level_channel_id = Column(BigInteger, nullable=True)
    mute_role_id = Column(BigInteger, nullable=True)
    verification_enabled = Column(Boolean, default=False)
    verification_type = Column(String(20), default="simple")  # simple, captcha, advanced
    antispam_enabled = Column(Boolean, default=True)
    antiraid_enabled = Column(Boolean, default=True)
    antinuke_enabled = Column(Boolean, default=True)
    join_log_enabled = Column(Boolean, default=True)
    welcome_message = Column(Text, nullable=True)
    welcome_dm_enabled = Column(Boolean, default=False)
    autorole_id = Column(BigInteger, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class UserWarnings(Base):
    """Sistema de advertencias (warns) por usuario."""
    __tablename__ = 'user_warnings'

    id = Column(Integer, primary_key=True, autoincrement=True)
    guild_id = Column(BigInteger, nullable=False, index=True)
    user_id = Column(BigInteger, nullable=False, index=True)
    moderator_id = Column(BigInteger, nullable=False)
    reason = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    active = Column(Boolean, default=True)


class ModActions(Base):
    """Registro de todas las acciones de moderación."""
    __tablename__ = 'mod_actions'

    id = Column(Integer, primary_key=True, autoincrement=True)
    guild_id = Column(BigInteger, nullable=False, index=True)
    user_id = Column(BigInteger, nullable=False, index=True)
    moderator_id = Column(BigInteger, nullable=False)
    action_type = Column(String(20), nullable=False)  # warn, kick, ban, mute, unmute, unban
    reason = Column(Text, nullable=False)
    duration = Column(Integer, nullable=True)  # Duración en segundos para mutes/bans temporales
    timestamp = Column(DateTime, default=datetime.utcnow)
    case_number = Column(Integer, nullable=False)


class UserLevels(Base):
    """Sistema de niveles y experiencia por usuario."""
    __tablename__ = 'user_levels'

    guild_id = Column(BigInteger, primary_key=True)
    user_id = Column(BigInteger, primary_key=True)
    xp = Column(Integer, default=0)
    level = Column(Integer, default=0)
    messages_sent = Column(Integer, default=0)
    last_xp_time = Column(DateTime, nullable=True)


class SecurityEvents(Base):
    """Registro de eventos de seguridad."""
    __tablename__ = 'security_events'

    id = Column(Integer, primary_key=True, autoincrement=True)
    guild_id = Column(BigInteger, nullable=False, index=True)
    event_type = Column(String(50), nullable=False)  # raid, spam, nuke_attempt, suspicious_join
    user_id = Column(BigInteger, nullable=True)
    details = Column(JSON, nullable=True)
    severity = Column(String(20), nullable=False)  # low, medium, high, critical
    timestamp = Column(DateTime, default=datetime.utcnow)
    resolved = Column(Boolean, default=False)


class RaidProtection(Base):
    """Estado de protección contra raids por servidor."""
    __tablename__ = 'raid_protection'

    guild_id = Column(BigInteger, primary_key=True)
    beast_mode_active = Column(Boolean, default=False)
    beast_mode_activated_at = Column(DateTime, nullable=True)
    last_join_timestamp = Column(DateTime, nullable=True)
    join_count_last_minute = Column(Integer, default=0)
    locked_channels = Column(JSON, default=[])
    whitelist_users = Column(JSON, default=[])


class CustomCommands(Base):
    """Comandos personalizados por servidor."""
    __tablename__ = 'custom_commands'

    id = Column(Integer, primary_key=True, autoincrement=True)
    guild_id = Column(BigInteger, nullable=False, index=True)
    trigger = Column(String(100), nullable=False)
    response = Column(Text, nullable=False)
    creator_id = Column(BigInteger, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    usage_count = Column(Integer, default=0)


class LevelRoles(Base):
    """Roles que se otorgan al alcanzar ciertos niveles."""
    __tablename__ = 'level_roles'

    id = Column(Integer, primary_key=True, autoincrement=True)
    guild_id = Column(BigInteger, nullable=False, index=True)
    level = Column(Integer, nullable=False)
    role_id = Column(BigInteger, nullable=False)


class ReactionRoles(Base):
    """Sistema de reaction roles."""
    __tablename__ = 'reaction_roles'

    id = Column(Integer, primary_key=True, autoincrement=True)
    guild_id = Column(BigInteger, nullable=False, index=True)
    channel_id = Column(BigInteger, nullable=False)
    message_id = Column(BigInteger, nullable=False)
    emoji = Column(String(100), nullable=False)
    role_id = Column(BigInteger, nullable=False)


class Tickets(Base):
    """Sistema de tickets de soporte."""
    __tablename__ = 'tickets'

    id = Column(Integer, primary_key=True, autoincrement=True)
    guild_id = Column(BigInteger, nullable=False, index=True)
    channel_id = Column(BigInteger, nullable=False, unique=True)
    user_id = Column(BigInteger, nullable=False)
    category = Column(String(50), default="general")
    reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    closed_at = Column(DateTime, nullable=True)
    closed_by = Column(BigInteger, nullable=True)
    status = Column(String(20), default="open")  # open, closed


class TempActions(Base):
    """Acciones temporales programadas (mutes/bans temporales)."""
    __tablename__ = 'temp_actions'

    id = Column(Integer, primary_key=True, autoincrement=True)
    guild_id = Column(BigInteger, nullable=False, index=True)
    user_id = Column(BigInteger, nullable=False)
    action_type = Column(String(20), nullable=False)  # mute, ban
    expires_at = Column(DateTime, nullable=False)
    processed = Column(Boolean, default=False)


class Reminders(Base):
    """Sistema de recordatorios personales."""
    __tablename__ = 'reminders'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False, index=True)
    channel_id = Column(BigInteger, nullable=False)
    message = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    remind_at = Column(DateTime, nullable=False)
    processed = Column(Boolean, default=False)
