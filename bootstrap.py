import sqlite3
from pathlib import Path

from blog.container.di_container import DIContainer
from blog.repositories.users.interface import UsersRepository
from blog.repositories.users.sqlite import SqliteUsersRepository

BASE_DIR = Path(__file__).parent


def build_container() -> DIContainer:
    container = DIContainer()

    container.bind(sqlite3.Connection, sqlite3.connect(BASE_DIR / "blog.sqlite"))
    container.bind(UsersRepository, SqliteUsersRepository)

    return container
