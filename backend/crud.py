from databases import Database
import backend.models as models
import backend.schemas as schemas
from sqlalchemy import insert, select, update, delete
from typing import Optional


class TaskRepository:
    def __init__(self, database: Database):
        self.database = database

    async def get_all(
        self,
        completed: Optional[bool] = None,
        skip: int = 0,
        limit: int = 10
    ) -> list:
        """
        Получить все задачи с фильтрацией и пагинацией
        (пункты 1 и 2)
        """
        query = select(models.tasks)

        # Пункт 1: фильтрация по статусу выполнения
        if completed is not None:
            query = query.where(models.tasks.c.is_completed == completed)

        # Пункт 2: пагинация
        query = query.offset(skip).limit(limit)

        return await self.database.fetch_all(query)

    async def get_by_id(self, task_id: int):
        """Получить задачу по ID"""
        query = select(models.tasks).where(models.tasks.c.id == task_id)
        return await self.database.fetch_one(query)

    async def create(self, task: schemas.TaskCreate) -> int:
        """Создать новую задачу"""
        query = insert(models.tasks).values(
            title=task.title,
            description=task.description
        )
        return await self.database.execute(query)

    async def update(self, task_id: int, task: schemas.TaskUpdate) -> bool:
        """Обновить задачу"""
        values = {k: v for k, v in task.dict().items() if v is not None}
        if not values:
            return False
        query = update(models.tasks).where(
            models.tasks.c.id == task_id
        ).values(**values)
        result = await self.database.execute(query)
        return result > 0

    async def delete(self, task_id: int) -> bool:
        """Удалить задачу"""
        query = delete(models.tasks).where(models.tasks.c.id == task_id)
        result = await self.database.execute(query)
        return result > 0


class CategoryRepository:
    """Репозиторий для работы с категориями (пункт 3)"""

    def __init__(self, database: Database):
        self.database = database

    async def get_all(self) -> list:
        """Получить все категории"""
        query = select(models.categories)
        return await self.database.fetch_all(query)

    async def get_by_id(self, category_id: int):
        """Получить категорию по ID"""
        query = select(models.categories).where(models.categories.c.id == category_id)
        return await self.database.fetch_one(query)

    async def create(self, category: schemas.CategoryCreate) -> int:
        """Создать новую категорию"""
        query = insert(models.categories).values(
            name=category.name,
            description=category.description
        )
        return await self.database.execute(query)

    async def update(self, category_id: int, category: schemas.CategoryUpdate) -> bool:
        """Обновить категорию"""
        values = {k: v for k, v in category.dict().items() if v is not None}
        if not values:
            return False
        query = update(models.categories).where(
            models.categories.c.id == category_id
        ).values(**values)
        result = await self.database.execute(query)
        return result > 0

    async def delete(self, category_id: int) -> bool:
        """Удалить категорию"""
        query = delete(models.categories).where(models.categories.c.id == category_id)
        result = await self.database.execute(query)
        return result > 0

    # === Связь многие ко многим ===

    async def add_task_to_category(self, task_id: int, category_id: int) -> int:
        """Привязать задачу к категории"""
        query = insert(models.task_categories).values(
            task_id=task_id,
            category_id=category_id
        )
        return await self.database.execute(query)

    async def remove_task_from_category(self, task_id: int, category_id: int) -> bool:
        """Отвязать задачу от категории"""
        query = delete(models.task_categories).where(
            (models.task_categories.c.task_id == task_id) &
            (models.task_categories.c.category_id == category_id)
        )
        result = await self.database.execute(query)
        return result > 0

    async def get_categories_for_task(self, task_id: int) -> list:
        """Получить все категории задачи"""
        query = (
            select(models.categories)
            .select_from(
                models.categories.join(
                    models.task_categories,
                    models.categories.c.id == models.task_categories.c.category_id
                )
            )
            .where(models.task_categories.c.task_id == task_id)
        )
        return await self.database.fetch_all(query)

    async def get_tasks_for_category(self, category_id: int) -> list:
        """Получить все задачи категории"""
        query = (
            select(models.tasks)
            .select_from(
                models.tasks.join(
                    models.task_categories,
                    models.tasks.c.id == models.task_categories.c.task_id
                )
            )
            .where(models.task_categories.c.category_id == category_id)
        )
        return await self.database.fetch_all(query)
