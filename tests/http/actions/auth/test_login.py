import json

from blog.http.actions.auth.login import Login
from blog.http.auth.json_body_password_authentication import JsonBodyPasswordAuthentication
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from tests.fakes import InMemoryAuthTokensRepository
from tests.http.helpers import make_request


def make_login(tokens: InMemoryAuthTokensRepository) -> Login:
    users = InMemoryUsersRepository()
    users.save(User.create_from("ivan", "secret", Name("Ivan", "Ivanov")))
    return Login(JsonBodyPasswordAuthentication(users), tokens)


def test_it_returns_and_saves_token() -> None:
    tokens = InMemoryAuthTokensRepository()

    response = make_login(tokens).handle(
        make_request("POST", "/login", body={"username": "ivan", "password": "secret"})
    )

    token = json.loads(response.body())["data"]["token"]
    assert token in tokens.tokens
    assert len(token) == 80


def test_it_returns_401_for_wrong_password() -> None:
    response = make_login(InMemoryAuthTokensRepository()).handle(
        make_request("POST", "/login", body={"username": "ivan", "password": "wrong"})
    )

    assert response.status == 401
    assert json.loads(response.body())["reason"] == "Wrong username or password"
