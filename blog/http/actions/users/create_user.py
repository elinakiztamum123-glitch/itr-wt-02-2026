from blog.exceptions import HttpException, UserNotFoundException
from blog.http.actions.action import Action
from blog.http.request import Request
from blog.http.response import ErrorResponse, Response, SuccessfulResponse
from blog.person.name import Name
from blog.repositories.users.interface import UsersRepository
from blog.user import User


class CreateUser(Action):
    def __init__(self, users_repository: UsersRepository) -> None:
        self._users_repository = users_repository

    def handle(self, request: Request) -> Response:
        try:
            user = User.create_from(
                request.json_body_string("username"),
                request.json_body_string("password"),
                Name(request.json_body_string("first_name"), request.json_body_string("last_name")),
            )
        except HttpException as error:
            return ErrorResponse(str(error))

        if self._user_exists(user.username):
            return ErrorResponse(f"User already exists: {user.username}")

        self._users_repository.save(user)

        return SuccessfulResponse({"uuid": str(user.uuid)})

    def _user_exists(self, username: str) -> bool:
        try:
            self._users_repository.get_by_username(username)
        except UserNotFoundException:
            return False
        return True
