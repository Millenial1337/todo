from sqlalchemy import Table, Column, Integer, String, Boolean, DateTime, MetaData, ForeignKey
import datetime

# Метаданные для описания таблиц
metadata = MetaData()

# Таблица задач
tasks = Table(
    "tasks",
    metadata,
    Column("id", Integer, primary_key=True, index=True),
    Column("title", String(100), nullable=False),
    Column("description", String(500), nullable=True),
    Column("is_completed", Boolean, default=False),
    Column("created_at", DateTime, default=datetime.datetime.utcnow)
)

# Таблица категорий (пункт 3)
categories = Table(
    "categories",
    metadata,
    Column("id", Integer, primary_key=True, index=True),
    Column("name", String(100), nullable=False, unique=True),
    Column("description", String(500), nullable=True),
)

# Связь многие ко многим между tasks и categories (пункт 3)
task_categories = Table(
    "task_categories",
    metadata,
    Column("id", Integer, primary_key=True, index=True),
    Column("task_id", Integer, ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False),
    Column("category_id", Integer, ForeignKey("categories.id", ondelete="CASCADE"), nullable=False),
)
