from dataclasses import dataclass

from blog.uuid import UUID


@dataclass(frozen=True)
class Post:
    uuid: UUID
    user_uuid: UUID
    title: str
    text: str

    def __str__(self) -> str:
        return f"{self.user_uuid} пишет:\n{self.title}\n{self.text}"
