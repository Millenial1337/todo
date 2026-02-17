from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# === Схемы для задач ===

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100, description="Название задачи")
    description: Optional[str] = Field(None, max_length=500, description="Описание задачи")

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    is_completed: Optional[bool] = Field(None)

class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    is_completed: bool
    created_at: datetime

    model_config = {"from_attributes": True}

class TaskWithCategories(TaskResponse):
    categories: List["CategoryResponse"] = []


# === Схемы для категорий (пункт 3) ===

class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Название категории")
    description: Optional[str] = Field(None, max_length=500, description="Описание категории")

class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)

class CategoryResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]

    model_config = {"from_attributes": True}

class CategoryWithTasks(CategoryResponse):
    tasks: List[TaskResponse] = []

class TaskCategoryLink(BaseModel):
    task_id: int
    category_id: int


TaskWithCategories.model_rebuild()
