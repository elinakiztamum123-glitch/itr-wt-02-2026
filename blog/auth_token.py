from dataclasses import dataclass
from datetime import datetime

from blog.uuid import UUID


@dataclass(frozen=True)
class AuthToken:
    token: str
    user_uuid: UUID
    expires_on: datetime

    def __str__(self) -> str:
        return self.token
