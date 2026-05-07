# alembic/env.py
from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context

from core.config import settings  # 引入你的统一配置
from db.session import Base  # 你的 SQLAlchemy Base

# 引入所有 models，保证 metadata 完整
import models.user
import models.image

# this is the Alembic Config object
config = context.config

# 1️⃣ 动态注入数据库 URL
db_url = (
    f"mysql+pymysql://{settings.DB_USER}:{settings.DB_PASSWORD}"
    f"@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}?charset=utf8mb4"
)
config.set_main_option("sqlalchemy.url", db_url)

# 2️⃣ logging 配置
fileConfig(config.config_file_name)

# 3️⃣ target metadata for 'autogenerate'
target_metadata = Base.metadata

# 4️⃣ Run migrations
def run_migrations_offline():
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True)

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            compare_server_default=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()