import inspect
from typing import Any, get_type_hints

from blog.exceptions import NotFoundException


class DIContainer:
    def __init__(self) -> None:
        self._resolves: dict[type, Any] = {}
        self._resolving: list[type] = []

    def bind(self, type_: type, resolver: type | object) -> None:
        self._resolves[type_] = resolver

    def singleton[T](self, type_: type[T], cls: type[T]) -> None:
        """Создаёт один экземпляр класса и привязывает его к указанному типу."""
        self.bind(type_, self.get(cls))

    def get[T](self, type_: type[T]) -> T:
        if type_ in self._resolving:
            start = self._resolving.index(type_)
            cycle = self._resolving[start:] + [type_]
            path = " -> ".join(cls.__name__ for cls in cycle)
            raise NotFoundException(f"Circular dependency: {path}")

        self._resolving.append(type_)
        try:
            return self._resolve(type_)
        finally:
            self._resolving.pop()

    def _resolve[T](self, type_: type[T]) -> T:
        if type_ in self._resolves:
            resolver = self._resolves[type_]
            if isinstance(resolver, type):
                return self.get(resolver)
            return resolver

        if not self._can_create(type_):
            raise NotFoundException(f"Cannot resolve type: {self._type_name(type_)}")

        constructor = type_.__init__
        if constructor is object.__init__:
            return type_()

        hints = get_type_hints(constructor)
        arguments: dict[str, Any] = {}

        for name, parameter in inspect.signature(constructor).parameters.items():
            if name == "self" or parameter.kind in (
                parameter.VAR_POSITIONAL,
                parameter.VAR_KEYWORD,
            ):
                continue

            if name not in hints:
                raise NotFoundException(
                    f"Cannot resolve parameter without type hint: {type_.__qualname__}.{name}"
                )

            try:
                arguments[name] = self.get(hints[name])
            except NotFoundException:
                if parameter.default is parameter.empty:
                    raise

        return type_(**arguments)

    def has(self, type_: type) -> bool:
        try:
            self.get(type_)
        except NotFoundException:
            return False
        return True

    @staticmethod
    def _can_create(type_: object) -> bool:
        return (
            isinstance(type_, type)
            and type_.__module__ != "builtins"
            and not inspect.isabstract(type_)
            and (type_.__init__ is object.__init__ or inspect.isfunction(type_.__init__))
        )

    @staticmethod
    def _type_name(type_: object) -> str:
        if isinstance(type_, type):
            return f"{type_.__module__}.{type_.__qualname__}"
        return repr(type_)
