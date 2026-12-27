from abc import ABC, abstractmethod

from blog.auth_token import AuthToken


class AuthTokensRepository(ABC):
    @abstractmethod
    def save(self, auth_token: AuthToken) -> None: ...

    @abstractmethod
    def get(self, token: str) -> AuthToken: ...

    @abstractmethod
    def delete(self, token: str) -> None: ...
