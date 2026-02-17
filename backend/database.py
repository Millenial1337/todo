from databases import Database
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
import backend.models as models

DATABASE_URL = "sqlite:///./tasks.db"

# Движок SQLAlchemy для создания таблиц
engine: Engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # Важно для SQLite
)

# Создаем таблицы, если их нет
models.metadata.create_all(bind=engine)

# Объект Database для выполнения асинхронных запросов
database = Database(DATABASE_URL)
