# Внешние зависимости
from contextlib import asynccontextmanager
from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator
# Внутренние модули
from backend.config import cfg
from backend.routers import router


async def startup():
    cfg.logger.info("Запускаем приложение...")


async def shutdown():
    cfg.logger.info("Останавливаем приложение...")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup логика
    await startup()
    yield
    # Shutdown логика
    await shutdown()


app = FastAPI(title="Task Manager", version=cfg.app_version, lifespan=lifespan)

app.include_router(router)

Instrumentator().instrument(app).expose(app)
