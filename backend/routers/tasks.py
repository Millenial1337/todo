from fastapi import APIRouter, HTTPException, Depends, Query, status
from typing import List, Optional
import backend.schemas as schemas
from backend.crud import TaskRepository, CategoryRepository
from backend.database import database

router = APIRouter(
    prefix="/tasks",
    tags=["tasks"],
    responses={404: {"description": "Not found"}}
)


async def get_task_repository():
    return TaskRepository(database)


async def get_category_repository():
    return CategoryRepository(database)


@router.get("/", response_model=List[schemas.TaskResponse])
async def get_tasks(
    completed: Optional[bool] = Query(None, description="Фильтр по статусу выполнения"),
    skip: int = Query(0, ge=0, description="Количество пропускаемых записей"),
    limit: int = Query(10, ge=1, le=100, description="Максимальное количество записей"),
    repo: TaskRepository = Depends(get_task_repository)
):
    """
    Получить все задачи с фильтрацией и пагинацией

    - **completed**: фильтр по статусу (true/false)
    - **skip**: смещение для пагинации
    - **limit**: количество записей на странице
    """
    tasks = await repo.get_all(completed=completed, skip=skip, limit=limit)
    return tasks


@router.get("/{task_id}", response_model=schemas.TaskWithCategories)
async def get_task(
    task_id: int,
    repo: TaskRepository = Depends(get_task_repository),
    cat_repo: CategoryRepository = Depends(get_category_repository)
):
    """Получить задачу по ID с её категориями"""
    task = await repo.get_by_id(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found"
        )
    categories = await cat_repo.get_categories_for_task(task_id)
    task_dict = dict(task._mapping)
    task_dict["categories"] = [dict(c._mapping) for c in categories]
    return task_dict


@router.post("/", response_model=schemas.TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    task: schemas.TaskCreate,
    repo: TaskRepository = Depends(get_task_repository)
):
    """Создать новую задачу"""
    task_id = await repo.create(task)
    created_task = await repo.get_by_id(task_id)
    return created_task


@router.put("/{task_id}", response_model=schemas.TaskResponse)
async def update_task(
    task_id: int,
    task: schemas.TaskUpdate,
    repo: TaskRepository = Depends(get_task_repository)
):
    """Обновить задачу"""
    existing = await repo.get_by_id(task_id)
    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found"
        )
    await repo.update(task_id, task)
    updated_task = await repo.get_by_id(task_id)
    return updated_task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: int,
    repo: TaskRepository = Depends(get_task_repository)
):
    """Удалить задачу"""
    deleted = await repo.delete(task_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found"
        )
    return None
