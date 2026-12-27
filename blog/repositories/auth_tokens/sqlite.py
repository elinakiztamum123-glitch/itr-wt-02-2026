import sqlite3
from datetime import datetime

from blog.auth_token import AuthToken
from blog.exceptions import AuthTokenRepositoryException
from blog.repositories.auth_tokens.interface import AuthTokensRepository
from blog.uuid import UUID


class SqliteAuthTokensRepository(AuthTokensRepository):
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection

    def save(self, auth_token: AuthToken) -> None:
        self._connection.execute(
            """
            INSERT INTO tokens (token, user_uuid, expires_on)
            VALUES (:token, :user_uuid, :expires_on)
            ON CONFLICT (token) DO UPDATE SET expires_on = :expires_on
            """,
            {
                "token": auth_token.token,
                "user_uuid": str(auth_token.user_uuid),
                # ISO 8601 с часовым поясом: 2026-10-17T12:00:00+00:00
                "expires_on": auth_token.expires_on.isoformat(),
            },
        )
        self._connection.commit()

    def get(self, token: str) -> AuthToken:
        row = self._connection.execute(
            "SELECT token, user_uuid, expires_on FROM tokens WHERE token = :token",
            {"token": token},
        ).fetchone()

        if row is None:
            raise AuthTokenRepositoryException(f"Cannot find token: {token}")

        token_value, user_uuid, expires_on = row
        return AuthToken(token_value, UUID(user_uuid), datetime.fromisoformat(expires_on))

    def delete(self, token: str) -> None:
        self._connection.execute("DELETE FROM tokens WHERE token = ?", (token,))
        self._connection.commit()
