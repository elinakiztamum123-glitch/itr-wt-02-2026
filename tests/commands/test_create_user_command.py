import logging

import pytest

from blog.commands.arguments import Arguments
from blog.commands.create_user_command import CreateUserCommand
from blog.exceptions import CommandException, UserNotFoundException, ArgumentException
from blog.repositories.users.dummy import DummyUsersRepository
from blog.repositories.users.interface import UsersRepository
from blog.user import User
from blog.uuid import UUID
from tests.dummy_logger import DummyLogger


class EmptyUsersRepository(UsersRepository):
    def __init__(self) -> None:
        self.saved: list[User] = []

    def save(self, user: User) -> None:
        self.saved.append(user)

    def get(self, uuid: UUID) -> User:
        raise UserNotFoundException("Not found")

    def get_by_username(self, username: str) -> User:
        raise UserNotFoundException("Not found")


def test_it_throws_an_exception_when_user_already_exists() -> None:
    command = CreateUserCommand(DummyUsersRepository())

    with pytest.raises(CommandException, match="User already exists: Ivan"):
        command.handle(Arguments({"username": "Ivan"}))

def test_it_requires_first_name() -> None:
    command = CreateUserCommand(EmptyUsersRepository())

    with pytest.raises(ArgumentException, match="No such argument: first_name"):
        command.handle(Arguments({"username": "Ivan", "last_name": "Ivanov"}))

def test_it_requires_last_name() -> None:
    command = CreateUserCommand(EmptyUsersRepository())

    with pytest.raises(ArgumentException, match="No such argument: last_name"):
        command.handle(Arguments({"username": "Ivan", "first_name": "Ivan"}))

def test_it_save_user_to_repository() -> None:
    repository = EmptyUsersRepository()
    command = CreateUserCommand(repository, DummyLogger())

    command.handle(Arguments({"username": "Ivan", "last_name": "Ivanov", "first_name": "Ivan"}))

    assert len(repository.saved) == 1
    assert repository.saved[0].username == "Ivan"
    assert str(repository.saved[0].name) == "Ivan Ivanov"

def test_it_logs_create_user(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.INFO, logger="test")
    command = CreateUserCommand(EmptyUsersRepository(), logging.getLogger("test"))

    command.handle(Arguments({"username": "Ivan", "last_name": "Ivanov", "first_name": "Ivan"}))

    assert "Create user command started" in caplog.text
    assert "User created:" in caplog.text