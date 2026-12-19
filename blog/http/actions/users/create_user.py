from blog.exceptions import HttpException, UserNotFoundException
from blog.http.actions.action import Action
from blog.http.request import Request
from blog.http.response import ErrorResponse, Response, SuccessfulResponse
from blog.person.name import Name
from blog.repositories.users.interface import UsersRepository
from blog.user import User
from blog.uuid import UUID


class CreateUser(Action):
    def __init__(self, users_repository: UsersRepository) -> None:
        self._users_repository = users_repository

    def handle(self, request: Request) -> Response:
        try:
            user = User(
                UUID.random(),
                self._text_field(request, "username"),
                Name(
                    self._text_field(request, "first_name"), self._text_field(request, "last_name")
                ),
            )
        except HttpException as error:
            return ErrorResponse(str(error))

        if self._user_exists(user.username):
            return ErrorResponse(f"User already exists: {user.username}")

        self._users_repository.save(user)

        return SuccessfulResponse({"uuid": str(user.uuid)})

    @staticmethod
    def _text_field(request: Request, field: str) -> str:
        value = request.json_body_field(field)
        if not isinstance(value, str):
            raise HttpException(f"Expected a string for field: {field}")
        return value

    def _user_exists(self, username: str) -> bool:
        try:
            self._users_repository.get_by_username(username)
        except UserNotFoundException:
            return False
        return True
