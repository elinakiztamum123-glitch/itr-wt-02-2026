import sqlite3

from blog.exceptions import UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.interface import UsersRepository
from blog.user import User
from blog.uuid import UUID


class SqliteUsersRepository(UsersRepository):
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection

    def save(self, user: User) -> None:
        self._connection.execute(
            """
            INSERT INTO users (uuid, username, password, first_name, last_name)
            VALUES (:uuid, :username, :password, :first_name, :last_name)
            ON CONFLICT (uuid) DO UPDATE SET
            first_name = :first_name,
            last_name = :last_name
            """,
            {
                "uuid": str(user.uuid),
                "username": user.username,
                "password": user.hashed_password,
                "first_name": user.name.first_name,
                "last_name": user.name.last_name,
            },
        )
        self._connection.commit()

    def get(self, uuid: UUID) -> User:
        cursor = self._connection.execute(
            """
            SELECT uuid, username, password, first_name, last_name FROM users WHERE uuid = :uuid
            """,
            {"uuid": str(uuid)},
        )
        return self._fetch_user(cursor, str(uuid))

    def get_by_username(self, username: str) -> User:
        cursor = self._connection.execute(
            """
            SELECT uuid, username, password, first_name, last_name FROM users WHERE username = :username
            """,
            {"username": username},
        )
        return self._fetch_user(cursor, username)

    def delete(self, uuid: UUID) -> None:
        cursor = self._connection.execute(
            "DELETE FROM users WHERE uuid = :uuid", {"uuid": str(uuid)}
        )
        self._connection.commit()
        if cursor.rowcount == 0:
            raise UserNotFoundException(f"User not found: {uuid}")

    def get_all(self) -> list[User]:
        cursor = self._connection.execute(
            "SELECT uuid, username, password, first_name, last_name FROM users"
        )
        return [self._row_to_user(row) for row in cursor.fetchall()]

    def _fetch_user(self, cursor: sqlite3.Cursor, payload: str) -> User:
        row = cursor.fetchone()
        if row is None:
            raise UserNotFoundException(f"User not found: {payload}")
        return self._row_to_user(row)

    @staticmethod
    def _row_to_user(row: tuple[str, str, str | None, str, str]) -> User:
        uuid, username, password, first_name, last_name = row
        # У пользователей, созданных до урока 9, пароля нет
        return User(UUID(uuid), username, password or "", Name(first_name, last_name))
