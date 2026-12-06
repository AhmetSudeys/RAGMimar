"""Alembic ortamı. Bağlantı adresi uygulama ayarlarından (DATABASE_URL) alınır."""
from logging.config import fileConfig

from alembic import context

from app.config import get_settings
from app.db import motor_olustur
from app.models import Base

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    context.configure(url=get_settings().database_url, target_metadata=target_metadata, literal_binds=True,
                      compare_type=True)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    motor = motor_olustur(get_settings().database_url)
    with motor.connect() as baglanti:
        context.configure(connection=baglanti, target_metadata=target_metadata, compare_type=True)
        with context.begin_transaction():
            context.run_migrations()
    motor.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
