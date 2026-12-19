import pytest

from blog.exceptions import UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from blog.uuid import UUID


def make_user(username: str) -> User:
    return User(UUID.random(), username, Name("Ivan", "Ivanov"))


def test_it_saves_and_finds_user_by_uuid() -> None:
    repository = InMemoryUsersRepository()
    user = make_user("ivan")

    repository.save(user)

    assert repository.get(user.uuid) == user


def test_it_finds_user_by_username() -> None:
    repository = InMemoryUsersRepository()
    repository.save(make_user("petr"))
    user = make_user("ivan")
    repository.save(user)

    result = repository.get_by_username("ivan")

    assert result == user


def test_it_reports_missing_username() -> None:
    repository = InMemoryUsersRepository()
    repository.save(make_user("ivan"))

    # В сообщении нет специальных символов регулярных выражений, экранирование не нужно.
    with pytest.raises(UserNotFoundException, match="User not found: nobody") as error:
        repository.get_by_username("nobody")

    assert str(error.value) == "User not found: nobody"


def test_it_deletes_user_by_uuid() -> None:
    repository = InMemoryUsersRepository()
    user = make_user("ivan")
    repository.save(user)

    repository.delete(user.uuid)

    with pytest.raises(UserNotFoundException):
        repository.get(user.uuid)
    with pytest.raises(UserNotFoundException):
        repository.delete(user.uuid)


def test_it_returns_an_independent_list_of_users() -> None:
    repository = InMemoryUsersRepository()
    user = make_user("ivan")
    repository.save(user)

    users = repository.get_all()
    users.clear()

    assert repository.get_all() == [user]
