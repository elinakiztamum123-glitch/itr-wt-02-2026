import json

import pytest

from blog.http.actions.users.create_user import CreateUser
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.uuid import UUID
from tests.http.helpers import make_request


@pytest.mark.parametrize("username", [5, ["a"]])
def test_it_rejects_non_string_username(username: object) -> None:
    repository = InMemoryUsersRepository()
    action = CreateUser(repository)
    request = make_request("POST", "/users/create", body={"username": username})

    response = action.handle(request)

    assert response.status == 400
    assert json.loads(response.body()) == {
        "success": False,
        "reason": "Expected a string for field: username",
    }
    assert repository.get_all() == []


BODY = {"username": "ivan", "password": "123", "first_name": "Иван", "last_name": "Иванов"}


def test_it_creates_user() -> None:
    repository = InMemoryUsersRepository()
    action = CreateUser(repository)

    response = action.handle(make_request("POST", "/users/create", body=BODY))

    data = json.loads(response.body())
    assert data["success"] is True
    assert repository.get(UUID(data["data"]["uuid"])).username == "ivan"


def test_it_returns_error_if_field_is_missing() -> None:
    action = CreateUser(InMemoryUsersRepository())

    response = action.handle(
        make_request("POST", "/users/create", body={"username": "ivan", "password": "123"})
    )

    assert response.status == 400
    assert json.loads(response.body())["reason"] == "No such field: first_name"


def test_it_returns_error_if_user_already_exists() -> None:
    action = CreateUser(InMemoryUsersRepository())
    action.handle(make_request("POST", "/users/create", body=BODY))

    response = action.handle(make_request("POST", "/users/create", body=BODY))

    assert response.status == 400
    assert json.loads(response.body())["reason"] == "User already exists: ivan"
