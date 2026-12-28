# Внешние зависимости
from typing import List
from fastapi import APIRouter, status, Response
# Внутренние модули
from ..schemas import TaskCreate, TaskRead
from ..crud import (
    sql_get_tasks,
    sql_add_task,
    sql_toggle_task,
    sql_delete_task
)


router = APIRouter(
    prefix="/api/tasks",
    tags=["Tasks"]
)


@router.get(
    "",
    response_model=List[TaskRead]
)
async def get_tasks():
    return await sql_get_tasks()


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=TaskRead
)
async def create_task(data: TaskCreate):
    return await sql_add_task(data=data)


@router.patch(
    "/{task_id}",
    response_model=TaskRead
)
async def toggle_task(task_id: int):
    return await sql_toggle_task(task_id=task_id)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_task(task_id: int):
    await sql_delete_task(task_id=task_id)

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )