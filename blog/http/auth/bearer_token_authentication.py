from datetime import UTC, datetime

from blog.exceptions import (
    AuthException,
    AuthTokenRepositoryException,
    HttpException,
    UserNotFoundException,
)
from blog.http.auth.authentication import TokenAuthentication
from blog.http.request import Request
from blog.repositories.auth_tokens.interface import AuthTokensRepository
from blog.repositories.users.interface import UsersRepository
from blog.user import User


class BearerTokenAuthentication(TokenAuthentication):
    HEADER_PREFIX = "Bearer "

    def __init__(
        self,
        auth_tokens_repository: AuthTokensRepository,
        users_repository: UsersRepository,
    ) -> None:
        self._auth_tokens_repository = auth_tokens_repository
        self._users_repository = users_repository

    def token(self, request: Request) -> str:
        try:
            header = request.header("Authorization")
        except HttpException as error:
            raise AuthException(str(error)) from error

        if not header.startswith(self.HEADER_PREFIX):
            raise AuthException(f"Malformed token: [{header}]")

        return header.removeprefix(self.HEADER_PREFIX)

    def user(self, request: Request) -> User:
        token = self.token(request)

        try:
            auth_token = self._auth_tokens_repository.get(token)
        except AuthTokenRepositoryException:
            raise AuthException(f"Bad token: [{token}]") from None

        if auth_token.expires_on <= datetime.now(UTC):
            raise AuthException(f"Token expired: [{token}]")

        try:
            return self._users_repository.get(auth_token.user_uuid)
        except UserNotFoundException as error:
            raise AuthException(str(error)) from error
