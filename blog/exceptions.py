class AppException(Exception):
    """Базовый класс"""


class InvalidArgumentException(AppException):
    pass


class UserNotFoundException(AppException):
    pass


class ArgumentException(AppException):
    pass


ArgumentsException = ArgumentException


class CommandException(AppException):
    pass
