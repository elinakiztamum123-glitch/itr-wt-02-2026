from blog.exceptions import HttpException, UserNotFoundException
from blog.http.actions.action import Action
from blog.http.request import Request
from blog.http.response import ErrorResponse, Response, SuccessfulResponse
from blog.repositories.users.interface import UsersRepository


class DeleteUser(Action):
    def __init__(self, users_repository: UsersRepository) -> None:
        self._users_repository = users_repository

    def handle(self, request: Request) -> Response:
        try:
            username = request.query("username")
            user = self._users_repository.get_by_username(username)
            self._users_repository.delete(user.uuid)
        except HttpException as error:
            return ErrorResponse(str(error))
        except UserNotFoundException as error:
            return ErrorResponse(str(error), status=404)

        return SuccessfulResponse()
