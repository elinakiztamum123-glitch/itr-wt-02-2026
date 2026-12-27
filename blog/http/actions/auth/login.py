import secrets
from datetime import UTC, datetime, timedelta

from blog.auth_token import AuthToken
from blog.exceptions import AuthException, HttpException
from blog.http.actions.action import Action
from blog.http.auth.authentication import PasswordAuthentication
from blog.http.request import Request
from blog.http.response import ErrorResponse, Response, SuccessfulResponse
from blog.repositories.auth_tokens.interface import AuthTokensRepository


class Login(Action):
    TOKEN_LIFETIME = timedelta(days=1)

    def __init__(
        self,
        password_authentication: PasswordAuthentication,
        auth_tokens_repository: AuthTokensRepository,
    ) -> None:
        self._password_authentication = password_authentication
        self._auth_tokens_repository = auth_tokens_repository

    def handle(self, request: Request) -> Response:
        try:
            user = self._password_authentication.user(request)
        except AuthException as error:
            if isinstance(error.__cause__, HttpException):
                return ErrorResponse(str(error))
            return ErrorResponse(str(error), status=401)

        auth_token = AuthToken(
            secrets.token_hex(40),
            user.uuid,
            datetime.now(UTC) + self.TOKEN_LIFETIME,
        )
        self._auth_tokens_repository.save(auth_token)

        return SuccessfulResponse({"token": str(auth_token)})
