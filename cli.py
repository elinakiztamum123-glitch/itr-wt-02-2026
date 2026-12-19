import sqlite3
import sys
from pathlib import Path

from blog.commands.arguments import Arguments
from blog.commands.create_user_command import CreateUserCommand
from blog.exceptions import AppException
from blog.repositories.users.sqlite import SqliteUsersRepository

connection = sqlite3.connect(Path(__file__).parent / "blog.sqlite")
command = CreateUserCommand(SqliteUsersRepository(connection))

try:
    command.handle(Arguments.from_argv(sys.argv[1:]))
except AppException as error:
    print(error)
    sys.exit(1)

print("Пользователь создан")
