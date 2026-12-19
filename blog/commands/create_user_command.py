import logging

from blog.commands.arguments import Arguments
from blog.exceptions import UserNotFoundException, CommandException
from blog.repositories.users.interface import UsersRepository
from blog.user import User
from blog.uuid import UUID
from blog.person.name import Name

class CreateUserCommand:
    def __init__(self, users_repository: UsersRepository, logger: logging.Logger) -> None:
        self._users_repository = users_repository
        self._logger = logger

    def handle(self, arguments: Arguments) -> None:
        self._logger.info("Create user command started")

        username = arguments.get("username")

        if self._user_exists(username):
            self._logger.warning("User already exists: %s", username)
            raise CommandException(f"User already exists: {username}")

        user = User(
            UUID.random(),
            username,
            Name(arguments.get("first_name"), arguments.get("last_name"))
        )
        self._users_repository.save(user)

        self._logger.info("User created: %s", user.uuid)

    def _user_exists(self, username: str) -> bool:
        try:
            self._users_repository.get_by_username(username)
        except UserNotFoundException:
            return False
        return True