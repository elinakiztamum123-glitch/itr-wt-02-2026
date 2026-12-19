import json
from collections.abc import Callable
from typing import Any
from wsgiref.util import setup_testing_defaults

import pytest

from blog.http.actions.users.find_by_username import FindByUsername
from blog.http.request import Request
from blog.http.response import Response

# При импорте http_server открывается blog.sqlite, и маршруты получают общий репозиторий.
# Тесты с запросами к базе зависят от её содержимого и могут менять данные друг друга.
# Для изоляции можно создавать маршруты с новым InMemoryUsersRepository в каждом тесте.
from http_server import application


def call_application(method: str, path: str) -> tuple[str, dict[str, str], dict[str, Any]]:
    environ = {"REQUEST_METHOD": method, "PATH_INFO": path}
    setup_testing_defaults(environ)
    calls: list[tuple[str, list[tuple[str, str]]]] = []
    chunks: list[bytes] = []

    def start_response(
        status: str, headers: list[tuple[str, str]], exc_info: object = None
    ) -> Callable[[bytes], None]:
        calls.append((status, headers))
        return chunks.append

    chunks.extend(application(environ, start_response))
    [(status, headers)] = calls
    return status, dict(headers), json.loads(b"".join(chunks))


def test_it_returns_404_for_unknown_path() -> None:
    status, headers, body = call_application("GET", "/nothing")

    assert status == "404 Not Found"
    assert headers["Content-Type"] == "application/json; charset=utf-8"
    assert body == {"success": False, "reason": "Route not found: GET /nothing"}


def test_it_returns_405_for_wrong_method() -> None:
    status, headers, body = call_application("POST", "/users/show")

    assert status == "405 Method Not Allowed"
    assert headers["Allow"] == "GET"
    assert headers["Content-Type"] == "application/json; charset=utf-8"
    assert body == {"success": False, "reason": "Method not allowed: POST /users/show"}


def test_it_hides_internal_error_details(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(self: FindByUsername, request: Request) -> Response:
        raise RuntimeError("Database failure")

    monkeypatch.setattr(FindByUsername, "handle", fail)

    status, _, body = call_application("GET", "/users/show")

    assert status == "500 Internal Server Error"
    assert body == {"success": False, "reason": "Internal server error"}
