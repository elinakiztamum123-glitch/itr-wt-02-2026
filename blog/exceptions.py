class AppException(Exception):
    """Базовый класс"""


class InvalidArgumentException(AppException):
    pass


class UserNotFoundException(AppException):
    pass


class ArgumentException(AppException):
    pass


class CommandException(AppException):
    pass


ArgumentsException = ArgumentException


class HttpException(AppException):
    pass


class NotFoundException(AppException):
    pass


class AuthException(AppException):
    pass


class AuthTokenRepositoryException(AppException):
    pass
