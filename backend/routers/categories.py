from fastapi import APIRouter, HTTPException, Depends, status
from typing import List
import backend.schemas as schemas
from backend.crud import CategoryRepository, TaskRepository
from backend.database import database

router = APIRouter(
    prefix="/categories",
    tags=["categories"],
    responses={404: {"description": "Not found"}}
)


async def get_category_repository():
    return CategoryRepository(database)


async def get_task_repository():
    return TaskRepository(database)


@router.get("/", response_model=List[schemas.CategoryResponse])
async def get_categories(
    repo: CategoryRepository = Depends(get_category_repository)
):
    """Получить все категории"""
    return await repo.get_all()


@router.get("/{category_id}", response_model=schemas.CategoryWithTasks)
async def get_category(
    category_id: int,
    repo: CategoryRepository = Depends(get_category_repository)
):
    """Получить категорию по ID с её задачами"""
    category = await repo.get_by_id(category_id)
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with id {category_id} not found"
        )
    tasks = await repo.get_tasks_for_category(category_id)
    cat_dict = dict(category._mapping)
    cat_dict["tasks"] = [dict(t._mapping) for t in tasks]
    return cat_dict


@router.post("/", response_model=schemas.CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
    category: schemas.CategoryCreate,
    repo: CategoryRepository = Depends(get_category_repository)
):
    """Создать новую категорию"""
    category_id = await repo.create(category)
    created = await repo.get_by_id(category_id)
    return created


@router.put("/{category_id}", response_model=schemas.CategoryResponse)
async def update_category(
    category_id: int,
    category: schemas.CategoryUpdate,
    repo: CategoryRepository = Depends(get_category_repository)
):
    """Обновить категорию"""
    existing = await repo.get_by_id(category_id)
    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with id {category_id} not found"
        )
    await repo.update(category_id, category)
    updated = await repo.get_by_id(category_id)
    return updated


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
    category_id: int,
    repo: CategoryRepository = Depends(get_category_repository)
):
    """Удалить категорию"""
    deleted = await repo.delete(category_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with id {category_id} not found"
        )
    return None


# === Эндпоинты для связи задач и категорий (многие ко многим) ===

@router.post("/{category_id}/tasks/{task_id}", status_code=status.HTTP_201_CREATED)
async def add_task_to_category(
    category_id: int,
    task_id: int,
    cat_repo: CategoryRepository = Depends(get_category_repository),
    task_repo: TaskRepository = Depends(get_task_repository)
):
    """Привязать задачу к категории"""
    category = await cat_repo.get_by_id(category_id)
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with id {category_id} not found"
        )
    task = await task_repo.get_by_id(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found"
        )
    await cat_repo.add_task_to_category(task_id, category_id)
    return {"message": f"Task {task_id} added to category {category_id}"}


@router.delete("/{category_id}/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_task_from_category(
    category_id: int,
    task_id: int,
    repo: CategoryRepository = Depends(get_category_repository)
):
    """Отвязать задачу от категории"""
    removed = await repo.remove_task_from_category(task_id, category_id)
    if not removed:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Link between task and category not found"
        )
    return None
