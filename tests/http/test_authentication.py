import io
import json
import sqlite3
from collections.abc import Iterator
from pathlib import Path
from wsgiref.util import setup_testing_defaults

import pytest

import bootstrap
import http_server
from blog.repositories.auth_tokens.interface import AuthTokensRepository
from blog.repositories.posts.interface import PostsRepository
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.repositories.users.interface import UsersRepository
from blog.uuid import UUID
from init_db import create_schema
from tests.fakes import InMemoryAuthTokensRepository, InMemoryPostsRepository

USER = {"username": "ivan", "first_name": "Ivan", "last_name": "Ivanov", "password": "secret"}


@pytest.fixture(autouse=True, params=["sqlite", "memory"])
def repositories(
    request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> Iterator[None]:
    monkeypatch.setattr(bootstrap, "BASE_DIR", tmp_path)
    monkeypatch.setenv("SQLITE_DB_PATH", "test.sqlite")
    monkeypatch.setattr(bootstrap, "build_logger", lambda: http_server.logger)
    container = bootstrap.build_container()
    create_schema(container.get(sqlite3.Connection))
    monkeypatch.setattr(http_server, "container", container)
    if request.param == "memory":
        container.bind(UsersRepository, InMemoryUsersRepository())
        container.bind(AuthTokensRepository, InMemoryAuthTokensRepository())
        container.bind(PostsRepository, InMemoryPostsRepository())
    try:
        yield
    finally:
        container.get(sqlite3.Connection).close()


def call(
    path: str, status: int, token: str | None = None, body: dict | None = None, query: str = ""
) -> dict:
    raw = json.dumps(body).encode()
    environ = {
        "REQUEST_METHOD": "DELETE" if path == "/posts/delete" else "POST",
        "PATH_INFO": path,
        "QUERY_STRING": query,
        "CONTENT_LENGTH": str(len(raw)),
        "wsgi.input": io.BytesIO(raw),
    }
    if token is not None:
        environ["HTTP_AUTHORIZATION"] = f"Bearer {token}"
    setup_testing_defaults(environ)
    statuses = []

    def start_response(line: str, headers: list) -> None:
        statuses.append(int(line.split()[0]))

    result = json.loads(b"".join(http_server.application(environ, start_response)))
    assert statuses == [status], result
    assert result["success"] == (status == 200)
    return result


def register(username: str = "ivan") -> str:
    call("/users/create", 200, body=USER | {"username": username})
    credentials = {"username": username, "password": USER["password"]}
    return call("/login", 200, body=credentials)["data"]["token"]


def test_logout_revokes_only_current_token() -> None:
    token = register()
    other = call("/login", 200, body=USER)["data"]["token"]
    call("/logout", 200, token)
    result = call("/posts/create", 401, token, {"title": "Post", "text": "Text"})
    assert result["reason"] == f"Bad token: [{token}]"
    call("/posts/create", 200, other, {"title": "Post", "text": "Text"})


def test_repeated_logout() -> None:
    token = register()
    call("/logout", 200, token)
    call("/logout", 401, token)


@pytest.mark.parametrize("token", [None, "wrong"])
@pytest.mark.parametrize("path", ["/logout", "/posts/create", "/posts/delete"])
def test_requires_valid_token(path: str, token: str | None) -> None:
    call(path, 401, token)


def test_wrong_password() -> None:
    call("/users/create", 200, body=USER)
    call("/login", 401, body=USER | {"password": "wrong"})


def test_only_author_can_delete_post() -> None:
    author = register()
    other = register("anna")
    post = call("/posts/create", 200, author, {"title": "Post", "text": "Text"})
    query = "uuid=" + post["data"]["uuid"]
    call("/posts/delete", 403, other, query=query)
    call("/posts/delete", 200, author, query=query)
    call("/posts/delete", 404, author, query=query)


def test_unknown_post() -> None:
    call("/posts/delete", 404, register(), query=f"uuid={UUID.random()}")


@pytest.mark.parametrize("query", ["", "uuid=invalid"])
def test_invalid_post_uuid(query: str) -> None:
    call("/posts/delete", 400, register(), query=query)


@pytest.mark.parametrize("value", [123, True, [], ""])
@pytest.mark.parametrize(
    ("path", "field"),
    [
        ("/users/create", "username"),
        ("/users/create", "first_name"),
        ("/users/create", "last_name"),
        ("/users/create", "password"),
        ("/login", "username"),
        ("/login", "password"),
        ("/posts/create", "title"),
    ],
)
def test_invalid_json_fields(path: str, field: str, value: object) -> None:
    token = register() if path == "/posts/create" else None
    result = call(path, 400, token, USER | {field: value})
    assert field in result["reason"]
