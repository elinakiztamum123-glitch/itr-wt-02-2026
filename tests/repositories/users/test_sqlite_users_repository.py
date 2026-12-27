import sqlite3
from collections.abc import Iterable

import pytest

from blog.exceptions import UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.sqlite import SqliteUsersRepository
from blog.user import User
from init_db import create_schema


@pytest.fixture
def connection() -> Iterable[sqlite3.Connection]:
    connection = sqlite3.connect(":memory:")
    create_schema(connection)
    yield connection
    connection.close()


def make_user(username: str = "ivan") -> User:
    return User.create_from(username, "secret", Name("ivan", "ivanov"))


def test_it_saves_and_finds_user_by_uuid(connection: sqlite3.Connection) -> None:
    repository = SqliteUsersRepository(connection)
    user = make_user()

    repository.save(user)

    assert repository.get(user.uuid) == user


def test_it_find_user_by_username(connection: sqlite3.Connection) -> None:
    repository = SqliteUsersRepository(connection)
    user = make_user("petr")

    repository.save(user)

    assert repository.get_by_username("petr") == user


def test_it_throws_an_exception_when_user_not_found(connection: sqlite3.Connection) -> None:
    repository = SqliteUsersRepository(connection)

    with pytest.raises(UserNotFoundException, match="User not found: nobody"):
        repository.get_by_username("nobody")


def test_it_update_name_of_existing_user(connection: sqlite3.Connection) -> None:
    repository = SqliteUsersRepository(connection)
    user = make_user("petr")

    repository.save(user)

    repository.save(User(user.uuid, user.username, user.hashed_password, Name("ivan", "Petrov")))

    assert repository.get(user.uuid).name == Name("ivan", "Petrov")
