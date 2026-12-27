from blog.exceptions import AuthException
from blog.http.actions.action import Action
from blog.http.auth.bearer_token_authentication import BearerTokenAuthentication
from blog.http.request import Request
from blog.http.response import ErrorResponse, Response, SuccessfulResponse
from blog.repositories.auth_tokens.interface import AuthTokensRepository


class Logout(Action):
    def __init__(
        self,
        authentication: BearerTokenAuthentication,
        auth_tokens_repository: AuthTokensRepository,
    ) -> None:
        self._authentication = authentication
        self._auth_tokens_repository = auth_tokens_repository

    def handle(self, request: Request) -> Response:
        try:
            self._authentication.user(request)
            token = self._authentication.token(request)
        except AuthException as error:
            return ErrorResponse(str(error), status=401)

        self._auth_tokens_repository.delete(token)
        return SuccessfulResponse()
