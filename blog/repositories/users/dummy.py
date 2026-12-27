from blog.exceptions import UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from blog.uuid import UUID


class DummyUsersRepository(InMemoryUsersRepository):
    def save(self, user: User) -> None:
        pass

    def get(self, uuid: UUID) -> User:
        raise UserNotFoundException("Not found")

    def get_by_username(self, username: str) -> User:
        return User.create_from("user123", "password", Name("first", "last"))
