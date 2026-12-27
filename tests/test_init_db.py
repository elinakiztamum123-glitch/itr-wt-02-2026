import sqlite3

from init_db import create_schema


def table_columns(connection: sqlite3.Connection, table: str) -> set[str]:
    return {row[1] for row in connection.execute(f"PRAGMA table_info({table})")}


def test_it_creates_all_tables() -> None:
    connection = sqlite3.connect(":memory:")

    create_schema(connection)

    assert "password" in table_columns(connection, "users")
    assert table_columns(connection, "posts") == {"uuid", "user_uuid", "title", "text"}
    assert table_columns(connection, "tokens") == {"token", "user_uuid", "expires_on"}


def test_it_adds_password_column_to_old_schema() -> None:
    connection = sqlite3.connect(":memory:")
    connection.execute(
        "CREATE TABLE users (uuid TEXT PRIMARY KEY, username TEXT UNIQUE, "
        "first_name TEXT, last_name TEXT)"
    )

    create_schema(connection)

    assert "password" in table_columns(connection, "users")
