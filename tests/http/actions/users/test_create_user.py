import json

import pytest

from blog.http.actions.users.create_user import CreateUser
from blog.repositories.users.in_memory import InMemoryUsersRepository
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
