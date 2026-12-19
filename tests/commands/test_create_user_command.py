import pytest

from blog.commands.arguments import Arguments
from blog.commands.create_user_command import CreateUserCommand
from blog.exceptions import ArgumentException, CommandException
from blog.person.name import Name
from blog.repositories.users.dummy import DummyUsersRepository
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from blog.uuid import UUID


class EmptyUsersRepository(InMemoryUsersRepository):
    def __init__(self) -> None:
        super().__init__()
        self.saved: list[User] = []

    def save(self, user: User) -> None:
        self.saved.append(user)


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
    command = CreateUserCommand(repository)

    command.handle(Arguments({"username": "Ivan", "last_name": "Ivanov", "first_name": "Ivan"}))

    assert len(repository.saved) == 1
    assert repository.saved[0].username == "Ivan"
    assert str(repository.saved[0].name) == "Ivan Ivanov"


class ExistingUsersRepository(EmptyUsersRepository):
    def get_by_username(self, username: str) -> User:
        return User(UUID.random(), username, Name("Ivan", "Ivanov"))


def test_it_does_not_save_a_duplicate_user() -> None:
    repository = ExistingUsersRepository()
    command = CreateUserCommand(repository)
    arguments = Arguments({"username": "Ivan", "first_name": "Ivan", "last_name": "Ivanov"})

    with pytest.raises(CommandException, match="User already exists: Ivan"):
        command.handle(arguments)

    assert repository.saved == []
