import json

from blog.http.actions.users.delete_user import DeleteUser
from blog.http.actions.users.find_by_username import FindByUsername
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from blog.uuid import UUID
from tests.http.helpers import make_request


def test_it_deletes_user_by_username() -> None:
    repository = InMemoryUsersRepository()
    repository.save(User(UUID.random(), "ivan", Name("Ivan", "Nikitin")))
    action = DeleteUser(repository)

    response = action.handle(make_request("DELETE", "/users/delete", query="username=ivan"))

    assert response.status == 200
    assert json.loads(response.body()) == {"success": True, "data": {}}
    show = FindByUsername(repository).handle(
        make_request("GET", "/users/show", query="username=ivan")
    )
    assert show.status == 404


def test_it_returns_not_found_for_missing_user() -> None:
    action = DeleteUser(InMemoryUsersRepository())

    response = action.handle(make_request("DELETE", "/users/delete", query="username=ivan"))

    assert response.status == 404
    assert json.loads(response.body()) == {"success": False, "reason": "User not found: ivan"}


def test_it_requires_username_for_deletion() -> None:
    action = DeleteUser(InMemoryUsersRepository())

    response = action.handle(make_request("DELETE", "/users/delete"))

    assert response.status == 400
    assert json.loads(response.body()) == {
        "success": False,
        "reason": "No such query param in the request: username",
    }
