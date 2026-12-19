import logging
import os
import sqlite3
import sys
from pathlib import Path

from dotenv import load_dotenv

from blog.container.di_container import DIContainer
from blog.repositories.users.interface import UsersRepository
from blog.repositories.users.sqlite import SqliteUsersRepository

BASE_DIR = Path(__file__).parent

def env_flag(name: str) -> bool:
    return os.environ.get(name, "0").strip().lower() in ("1", "true", "yes")

def build_logger() -> logging.Logger:
    logger = logging.getLogger("blog")
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()
    logger.propagate = False

    formatter = logging.Formatter("[%(asctime)s] %(name)s.%(levelname)s: %(message)s")

    if env_flag("LOG_TO_FILES"):
        logs_dir = BASE_DIR / "logs"
        logs_dir.mkdir(exist_ok=True)

        main_handler = logging.FileHandler(logs_dir / "blog.log", encoding="utf-8")
        main_handler.addFilter(lambda record: record.levelno < logging.ERROR)
        main_handler.setFormatter(formatter)
        logger.addHandler(main_handler)

        error_handler = logging.FileHandler(logs_dir / "blog.error.log", encoding="utf-8")
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(formatter)
        logger.addHandler(error_handler)

    if env_flag("LOG_TO_CONSOLE"):
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    if not logger.handlers:
        logger.addHandler(logging.NullHandler())

    return logger

def build_container() -> DIContainer:
    load_dotenv(BASE_DIR / ".env")

    container = DIContainer()

    db_path = BASE_DIR / os.environ.get("SQLITE_DB_PATH", "blog.sqlite")
    container.bind(sqlite3.Connection, sqlite3.connect(db_path))
    container.bind(UsersRepository, SqliteUsersRepository)
    container.bind(logging.Logger, build_logger())

    return container