from blog.commands.arguments import Arguments
from blog.exceptions import CommandException, UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.interface import UsersRepository
from blog.user import User
from blog.uuid import UUID


class CreateUserCommand:
    def __init__(self, users_repository: UsersRepository) -> None:
        self._users_repository = users_repository

    def handle(self, arguments: Arguments) -> None:
        username = arguments.get("username")

        if self._user_exists(username):
            raise CommandException(f"User already exists: {username}")

        self._users_repository.save(
            User(
                UUID.random(),
                username,
                Name(arguments.get("first_name"), arguments.get("last_name")),
            )
        )

    def _user_exists(self, username: str) -> bool:
        try:
            self._users_repository.get_by_username(username)
        except UserNotFoundException:
            return False
        return True
