import json

from blog.http.actions.users.find_by_username import FindByUsername
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from blog.uuid import UUID
from tests.http.helpers import make_request


def make_repository() -> InMemoryUsersRepository:
    repository = InMemoryUsersRepository()
    repository.save(User(UUID.random(), "ivan", Name("Ivan", "Nikitin")))
    return repository


def test_it_returns_error_response_if_no_username_provided() -> None:
    action = FindByUsername(make_repository())

    response = action.handle(make_request("GET", "/users/show"))

    assert response.status == 400
    assert json.loads(response.body()) == {
        "success": False,
        "reason": "No such query param in the request: username",
    }


def test_it_returns_error_response_if_user_not_found() -> None:
    action = FindByUsername(make_repository())

    response = action.handle(make_request("GET", "/users/show", query="username=petr"))

    assert response.status == 404
    assert json.loads(response.body()) == {"success": False, "reason": "User not found: petr"}


def test_it_returns_successful_response() -> None:
    action = FindByUsername(make_repository())

    response = action.handle(make_request("GET", "/users/show", query="username=ivan"))

    assert response.status == 200
    assert json.loads(response.body()) == {
        "success": True,
        "data": {"username": "ivan", "name": "Ivan Nikitin"},
    }
