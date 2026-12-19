from collections.abc import Mapping, Iterable

from blog.exceptions import ArgumentException

class Arguments:
    def __init__(self, arguments: Mapping[object, object]) -> None:
        self._arguments: dict[str, str] = {}

        for name, value in arguments.items():
            string_value = str(value).strip()
            if not string_value:
                continue
            self._arguments[str(name)] = string_value

    @staticmethod
    def from_argv(argv: Iterable[str]) -> "Arguments":
        arguments: dict[str, str] = {}

        for argument in argv:
            name, separator, value = argument.partition("=")
            if not separator:
                continue

            arguments[name] = value

        return Arguments(arguments)

    def get(self, name: str):
        if name not in self._arguments:
            raise  ArgumentException(f"No such argument: {name}")

        return self._arguments[name]
