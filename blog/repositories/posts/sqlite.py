import sqlite3

from blog.post import Post
from blog.repositories.posts.interface import PostsRepository
from blog.uuid import UUID


class SqlitePostsRepository(PostsRepository):
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection

    def save(self, post: Post) -> None:
        self._connection.execute(
            "INSERT INTO posts (uuid, user_uuid, title, text) "
            "VALUES (:uuid, :user_uuid, :title, :text)",
            {
                "uuid": str(post.uuid),
                "user_uuid": str(post.user_uuid),
                "title": post.title,
                "text": post.text,
            },
        )
        self._connection.commit()

    def get(self, uuid: UUID) -> Post | None:
        row = self._connection.execute(
            "SELECT user_uuid, title, text FROM posts WHERE uuid = ?", (str(uuid),)
        ).fetchone()
        if row is None:
            return None
        return Post(uuid, UUID(row[0]), row[1], row[2])

    def delete(self, uuid: UUID) -> None:
        self._connection.execute("DELETE FROM posts WHERE uuid = ?", (str(uuid),))
        self._connection.commit()
