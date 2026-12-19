from collections.abc import Iterable, Mapping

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

    def get(self, name: str, default: str | None = None) -> str | None:
        if name in self._arguments:
            return self._arguments[name]
        if default is not None:
            return default
        raise ArgumentException(f"No such argument: {name}")
