import sqlite3
from datetime import UTC, datetime, timedelta

import pytest

from blog.auth_token import AuthToken
from blog.exceptions import AuthTokenRepositoryException
from blog.repositories.auth_tokens.sqlite import SqliteAuthTokensRepository
from blog.uuid import UUID
from init_db import create_schema


def make_repository() -> SqliteAuthTokensRepository:
    connection = sqlite3.connect(":memory:")
    create_schema(connection)
    return SqliteAuthTokensRepository(connection)


def test_it_saves_and_gets_token() -> None:
    repository = make_repository()
    token = AuthToken("abc", UUID.random(), datetime.now(UTC) + timedelta(days=1))

    repository.save(token)

    assert repository.get("abc") == token


def test_it_keeps_timezone_of_expires_on() -> None:
    repository = make_repository()
    repository.save(AuthToken("abc", UUID.random(), datetime.now(UTC) + timedelta(days=1)))

    expires_on = repository.get("abc").expires_on

    assert expires_on.tzinfo is not None
    assert expires_on > datetime.now(UTC)


def test_it_throws_an_exception_when_token_not_found() -> None:
    with pytest.raises(AuthTokenRepositoryException, match="Cannot find token: nope"):
        make_repository().get("nope")
