# Внешние зависимости
import os
import sys
import configparser
from pathlib import Path
from sqlalchemy import URL


BASE_DIR = Path(__file__).resolve().parent.parent

TEMPLATE_PATH = BASE_DIR / "alembic.ini.example"
CONFIG_PATH = BASE_DIR / "alembic.ini"


def generate_config() -> None:
    """Генерируем конфигурацию Alembic из переменных окружения."""

    database_url = URL.create(
        drivername="postgresql+asyncpg",
        username=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        host=os.getenv("POSTGRES_HOST", "db"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        database=os.environ["POSTGRES_DB"]
    )

    config = configparser.ConfigParser(
        interpolation=None
    )

    with TEMPLATE_PATH.open("r", encoding="utf-8") as file:
        config.read_file(file)

    config.set(
        "alembic",
        "sqlalchemy.url",
        database_url.render_as_string(
            hide_password=False
        ).replace("%", "%%")
    )

    # Создаём файл с доступом только для владельца
    fd = os.open(
        CONFIG_PATH,
        os.O_WRONLY | os.O_CREAT | os.O_TRUNC,
        0o600
    )

    with os.fdopen(fd, "w", encoding="utf-8") as file:
        os.fchmod(file.fileno(), 0o600)
        config.write(file)

    print("Alembic configuration generated successfully")


if __name__ == "__main__":
    generate_config()

    # Выполняем команду, переданную из Docker CMD
    if len(sys.argv) > 1:
        os.execvp(sys.argv[1], sys.argv[1:])