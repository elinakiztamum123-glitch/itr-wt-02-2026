from contextlib import ExitStack

from blog.exceptions import UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.repositories.users.interface import UsersRepository
from blog.user import User
from blog.uuid import UUID
from swap_demo import sqlite_repository


def check_repository(repository: UsersRepository) -> None:
    assert repository.get_all() == []
    first = User(UUID.random(), "ivan", Name("Иван", "Иванов"))
    second = User(UUID.random(), "anna", Name("Анна", "Петрова"))
    repository.save(first)
    repository.save(second)

    users = repository.get_all()
    assert len(users) == 2 and first in users and second in users
    users.clear()
    assert len(repository.get_all()) == 2

    repository.delete(first.uuid)
    assert repository.get_all() == [second]
    for operation in (repository.get, repository.delete):
        try:
            operation(first.uuid)
        except UserNotFoundException:
            pass
        else:
            raise AssertionError("Expected UserNotFoundException")

    repository.delete(second.uuid)
    assert repository.get_all() == []
    print(f"{type(repository).__name__}: delete и get_all проверены")


if __name__ == "__main__":
    with ExitStack() as stack:
        check_repository(InMemoryUsersRepository())
        check_repository(sqlite_repository(stack))
