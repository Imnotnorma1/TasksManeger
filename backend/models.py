# Внешние зависимости
from datetime import datetime
from typing import Optional
import sqlalchemy as sa
import sqlalchemy.orm as so
from sqlalchemy.ext.asyncio import AsyncAttrs


# Базовая модель
class Base(AsyncAttrs, so.DeclarativeBase):
    created_at: so.Mapped[datetime] = so.mapped_column(
        sa.DateTime(timezone=True),
        server_default=sa.func.now(),
        nullable=False
    )

    updated_at: so.Mapped[Optional[datetime]] = so.mapped_column(
        sa.DateTime(timezone=True),
        server_default=sa.func.now(),
        onupdate=sa.func.now(),
        nullable=True
    )

    def update_from_dict(self, data: dict):
        columns = {c.name for c in self.__table__.columns}

        for key, value in data.items():
            if key in columns and key not in (
                "id", "created_at", "updated_at"
            ):
                setattr(self, key, value)

    def to_dict(self):
        return {
            c.name: getattr(self, c.name)
            for c in self.__table__.columns
        }


# Задачи
class Task(Base):
    __tablename__ = "tasks"

    id: so.Mapped[int] = so.mapped_column(
        sa.Integer,
        primary_key=True
    )

    title: so.Mapped[str] = so.mapped_column(
        sa.String(255),
        nullable=False
    )

    completed: so.Mapped[bool] = so.mapped_column(
        sa.Boolean,
        default=False,
        server_default=sa.false(),
        nullable=False
    )

    def __repr__(self):
        return f"<Task(id={self.id}, completed={self.completed})>"

    def __str__(self):
        return self.title