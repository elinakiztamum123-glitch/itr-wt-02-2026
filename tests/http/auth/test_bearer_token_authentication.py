from datetime import UTC, datetime, timedelta

import pytest

from blog.auth_token import AuthToken
from blog.exceptions import AuthException
from blog.http.auth.bearer_token_authentication import BearerTokenAuthentication
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from tests.fakes import InMemoryAuthTokensRepository
from tests.http.helpers import make_request


def make_authentication(expires_in: timedelta = timedelta(days=1)) -> BearerTokenAuthentication:
    users = InMemoryUsersRepository()
    user = User.create_from("ivan", "secret", Name("Ivan", "Ivanov"))
    users.save(user)

    tokens = InMemoryAuthTokensRepository()
    tokens.save(AuthToken("good", user.uuid, datetime.now(UTC) + expires_in))

    return BearerTokenAuthentication(tokens, users)


def bearer(value: str) -> dict[str, str]:
    return {"Authorization": value}


def test_it_returns_user_by_token() -> None:
    request = make_request(headers=bearer("Bearer good"))

    assert make_authentication().user(request).username == "ivan"


def test_it_throws_when_header_is_absent() -> None:
    with pytest.raises(AuthException, match="No such header in the request: Authorization"):
        make_authentication().user(make_request())


def test_it_throws_when_token_is_malformed() -> None:
    with pytest.raises(AuthException, match=r"Malformed token: \[Basic good\]"):
        make_authentication().user(make_request(headers=bearer("Basic good")))


def test_it_throws_when_token_is_unknown() -> None:
    with pytest.raises(AuthException, match=r"Bad token: \[bad\]"):
        make_authentication().user(make_request(headers=bearer("Bearer bad")))


def test_it_throws_when_token_is_expired() -> None:
    authentication = make_authentication(expires_in=timedelta(seconds=-1))

    with pytest.raises(AuthException, match=r"Token expired: \[good\]"):
        authentication.user(make_request(headers=bearer("Bearer good")))
