from contextlib import ExitStack

from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.repositories.users.interface import UsersRepository
from blog.repositories.users.sqlite import SqliteUsersRepository
from blog.user import User
from blog.uuid import UUID
from init_db import create_schema


def sqlite_repository(stack: ExitStack) -> SqliteUsersRepository:
    import sqlite3

    connection = sqlite3.connect(":memory:")
    stack.callback(connection.close)
    create_schema(connection)
    return SqliteUsersRepository(connection)


def demo(users_repository: UsersRepository) -> None:
    # Интерфейс гарантирует одинаковые методы сохранения и поиска для обоих хранилищ.
    users = [
        User(UUID.random(), "ivan", Name("Иван", "Иванов")),
        User(UUID.random(), "anna", Name("Анна", "Петрова")),
    ]
    for user in users:
        users_repository.save(user)
    for user in users:
        print(users_repository.get_by_username(user.username))


if __name__ == "__main__":
    with ExitStack() as stack:
        users_repository = InMemoryUsersRepository()  # Или sqlite_repository(stack)
        demo(users_repository)
