import pytest

from blog.exceptions import AuthException
from blog.http.auth.json_body_password_authentication import JsonBodyPasswordAuthentication
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from tests.http.helpers import make_request


def make_authentication() -> JsonBodyPasswordAuthentication:
    repository = InMemoryUsersRepository()
    repository.save(User.create_from("ivan", "secret", Name("Ivan", "Ivanov")))
    return JsonBodyPasswordAuthentication(repository)


def test_it_returns_user_for_correct_password() -> None:
    request = make_request("POST", "/login", body={"username": "ivan", "password": "secret"})

    assert make_authentication().user(request).username == "ivan"


@pytest.mark.parametrize(
    "body",
    [
        {"username": "ivan", "password": "wrong"},
        {"username": "nobody", "password": "secret"},
    ],
)
def test_it_does_not_reveal_which_part_is_wrong(body: dict[str, str]) -> None:
    with pytest.raises(AuthException, match="^Wrong username or password$"):
        make_authentication().user(make_request("POST", "/login", body=body))


def test_it_throws_when_password_is_missing() -> None:
    with pytest.raises(AuthException, match="No such field: password"):
        make_authentication().user(make_request("POST", "/login", body={"username": "ivan"}))
