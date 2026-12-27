import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    uuid TEXT NOT NULL PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    password TEXT
);

CREATE TABLE IF NOT EXISTS posts (
    uuid TEXT NOT NULL PRIMARY KEY,
    user_uuid TEXT NOT NULL REFERENCES users(uuid),
    title TEXT NOT NULL,
    text TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS tokens (
    token TEXT NOT NULL PRIMARY KEY,
    user_uuid TEXT NOT NULL,
    expires_on TEXT NOT NULL
);
"""


def create_schema(connection: sqlite3.Connection) -> None:
    connection.executescript(SCHEMA)

    # Миграция: в базе с урока 4 таблица users создана без колонки password
    columns = {row[1] for row in connection.execute("PRAGMA table_info(users)")}
    if "password" not in columns:
        connection.execute("ALTER TABLE users ADD COLUMN password TEXT")
        connection.commit()


if __name__ == "__main__":
    db_path = Path(__file__).parent / "blog.sqlite"
    connection = sqlite3.connect(db_path)
    create_schema(connection)
    connection.close()
    print(f"База данных готова: {db_path.name}")
