import logging

import pytest

from blog.commands.arguments import Arguments
from blog.commands.create_user_command import CreateUserCommand
from blog.exceptions import ArgumentException, CommandException
from blog.person.name import Name
from blog.repositories.users.dummy import DummyUsersRepository
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from tests.dummy_logger import DummyLogger


class EmptyUsersRepository(InMemoryUsersRepository):
    def __init__(self) -> None:
        super().__init__()
        self.saved: list[User] = []

    def save(self, user: User) -> None:
        self.saved.append(user)


def test_it_throws_an_exception_when_user_already_exists() -> None:
    command = CreateUserCommand(DummyUsersRepository(), DummyLogger())

    with pytest.raises(CommandException, match="User already exists: Ivan"):
        command.handle(Arguments({"username": "Ivan"}))


def test_it_requires_password() -> None:
    command = CreateUserCommand(EmptyUsersRepository(), DummyLogger())

    with pytest.raises(ArgumentException, match="No such argument: password"):
        command.handle(Arguments({"username": "Ivan", "first_name": "Ivan", "last_name": "Ivanov"}))


def test_it_requires_first_name() -> None:
    command = CreateUserCommand(EmptyUsersRepository(), DummyLogger())

    with pytest.raises(ArgumentException, match="No such argument: first_name"):
        command.handle(Arguments({"username": "Ivan", "password": "123", "last_name": "Ivanov"}))


def test_it_requires_last_name() -> None:
    command = CreateUserCommand(EmptyUsersRepository(), DummyLogger())

    with pytest.raises(ArgumentException, match="No such argument: last_name"):
        command.handle(Arguments({"username": "Ivan", "password": "123", "first_name": "Ivan"}))


def test_it_save_user_to_repository() -> None:
    repository = EmptyUsersRepository()
    command = CreateUserCommand(repository, DummyLogger())

    command.handle(
        Arguments(
            {"username": "Ivan", "password": "123", "last_name": "Ivanov", "first_name": "Ivan"}
        )
    )

    assert len(repository.saved) == 1
    assert repository.saved[0].username == "Ivan"
    assert str(repository.saved[0].name) == "Ivan Ivanov"
    assert repository.saved[0].check_password("123")


class ExistingUsersRepository(EmptyUsersRepository):
    def get_by_username(self, username: str) -> User:
        return User.create_from(username, "secret", Name("Ivan", "Ivanov"))


def test_it_does_not_save_a_duplicate_user() -> None:
    repository = ExistingUsersRepository()
    command = CreateUserCommand(repository, DummyLogger())
    arguments = Arguments({"username": "Ivan", "first_name": "Ivan", "last_name": "Ivanov"})

    with pytest.raises(CommandException, match="User already exists: Ivan"):
        command.handle(arguments)

    assert repository.saved == []


def test_it_logs_create_user(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.INFO, logger="test")
    command = CreateUserCommand(EmptyUsersRepository(), logging.getLogger("test"))

    command.handle(
        Arguments(
            {"username": "Ivan", "password": "123", "last_name": "Ivanov", "first_name": "Ivan"}
        )
    )

    assert "Create user command started" in caplog.text
    assert "User created:" in caplog.text
