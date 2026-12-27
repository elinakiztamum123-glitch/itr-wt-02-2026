from abc import ABC, abstractmethod

from blog.post import Post
from blog.uuid import UUID


class PostsRepository(ABC):
    @abstractmethod
    def save(self, post: Post) -> None: ...

    @abstractmethod
    def get(self, uuid: UUID) -> Post | None: ...

    @abstractmethod
    def delete(self, uuid: UUID) -> None: ...
