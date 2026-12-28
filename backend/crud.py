# Внешние зависимости
from typing import Sequence, Optional
import sqlalchemy as sa
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException, status
# Внутренние модули
from backend.config import cfg
from backend.database import connection
from backend.models import Task
from backend.schemas import TaskCreate


@connection
async def sql_ping(session: AsyncSession) -> bool:
    """Проверяем доступность базы данных"""
    try:
        result = await session.execute(sa.text("SELECT 1"))

        return result.scalar_one() == 1

    except SQLAlchemyError as e:
        cfg.logger.error(f"Database ping error: {e}")

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database unavailable"
        ) from e

    except Exception as e:
        cfg.logger.error(f"Unexpected database ping error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unexpected server error"
        )


@connection
async def sql_get_tasks(
    session: AsyncSession
) -> Sequence[Task]:
    """Получаем все задачи"""
    try:
        tasks_result = await session.execute(
            sa.select(Task)
            .order_by(Task.id.desc())
        )

        return tasks_result.scalars().all()

    except SQLAlchemyError as e:
        cfg.logger.error(f"Database get tasks error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error"
        )

    except Exception as e:
        cfg.logger.error(f"Unexpected database get tasks error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unexpected server error"
        )


@connection
async def sql_add_task(
    data: TaskCreate,
    session: AsyncSession
) -> Optional[Task]:
    """Создаем новую задачу"""
    try:
        result = await session.execute(
            sa.insert(Task)
            .values(
                title=data.title
            )
            .returning(Task)
        )
        task = result.scalar_one()

        await session.commit()

        return task

    except SQLAlchemyError as e:
        cfg.logger.error(f"Database add new task error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error"
        )

    except Exception as e:
        cfg.logger.error(f"Unexpected database add new task error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unexpected server error"
        )


@connection
async def sql_toggle_task(
    task_id: int,
    session: AsyncSession
) -> Task:
    """Переключаем задачу"""
    try:
        result = await session.execute(
            sa.update(Task)
            .where(Task.id == task_id)
            .values(completed=sa.not_(Task.completed))
            .returning(Task)
        )

        task = result.scalar_one_or_none()

        if task is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )

        await session.commit()

        return task

    except HTTPException:
        raise

    except SQLAlchemyError as e:
        cfg.logger.error(f"Database toggle task error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error"
        )

    except Exception as e:
        cfg.logger.error(f"Unexpected database toggle task error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unexpected server error"
        )


@connection
async def sql_delete_task(
    task_id: int,
    session: AsyncSession
) -> None:
    """Удаляем задачу"""
    try:
        result = await session.execute(
            sa.delete(Task)
            .where(Task.id == task_id)
            .returning(Task.id)
        )

        deleted_id = result.scalar_one_or_none()

        if deleted_id is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )

        await session.commit()

    except HTTPException:
        raise

    except SQLAlchemyError as e:
        cfg.logger.error(f"Database detele task error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error"
        )

    except Exception as e:
        cfg.logger.error(f"Unexpected detele toggle task error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unexpected server error"
        )