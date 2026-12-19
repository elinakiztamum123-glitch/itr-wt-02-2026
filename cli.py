import sys

from blog.commands.arguments import Arguments
from blog.commands.create_user_command import CreateUserCommand
from blog.exceptions import AppException
from bootstrap import build_container

container = build_container()
command = container.get(CreateUserCommand)

try:
    command.handle(Arguments.from_argv(sys.argv[1:]))
except AppException as error:
    print(error)
    sys.exit(1)

print("Пользователь создан")
