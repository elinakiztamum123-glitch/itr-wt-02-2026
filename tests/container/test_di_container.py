import pytest

from blog.container.di_container import DIContainer
from blog.container.fixtures import (
    A,
    ClassWithoutTypeHint,
    OptionalA,
    SomeClassDependingOnAnother,
    SomeClassWithDefault,
    SomeClassWithoutDependencies,
    SomeClassWithParameter,
    SomeClassWithStringAnnotation,
)
from blog.exceptions import NotFoundException
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.repositories.users.interface import UsersRepository
from blog.repositories.users.sqlite import SqliteUsersRepository


def test_it_throws_an_exception_if_cannot_resolve_type() -> None:
    container = DIContainer()

    with pytest.raises(
        NotFoundException,
        match="Cannot resolve type: blog.repositories.users.interface.UsersRepository",
    ):
        container.get(UsersRepository)


def test_it_does_not_resolve_builtin_types() -> None:
    container = DIContainer()

    with pytest.raises(NotFoundException, match="Cannot resolve type: builtins.int"):
        container.get(SomeClassWithParameter)


def test_it_resolves_class_without_dependencies() -> None:
    container = DIContainer()

    assert isinstance(container.get(SomeClassWithoutDependencies), SomeClassWithoutDependencies)


def test_it_resolves_class_by_contract() -> None:
    container = DIContainer()
    container.bind(UsersRepository, InMemoryUsersRepository)

    assert isinstance(container.get(UsersRepository), InMemoryUsersRepository)


def test_it_returns_predefined_object() -> None:
    container = DIContainer()
    predefined = SomeClassWithParameter(12)
    container.bind(SomeClassWithParameter, predefined)

    assert container.get(SomeClassWithParameter) is predefined


def test_it_resolves_class_with_dependencies() -> None:
    container = DIContainer()
    value = 12
    container.bind(SomeClassWithParameter, SomeClassWithParameter(value))

    obj = container.get(SomeClassDependingOnAnother)

    assert isinstance(obj.one, SomeClassWithoutDependencies)
    assert obj.two.value == value


def test_it_resolves_string_annotations() -> None:
    container = DIContainer()

    obj = container.get(SomeClassWithStringAnnotation)

    assert isinstance(obj.dependency, SomeClassWithoutDependencies)


def test_it_uses_default_value_when_type_cannot_be_resolved() -> None:
    container = DIContainer()

    assert container.get(SomeClassWithDefault).value == 5


def test_it_reports_whether_it_has_type() -> None:
    container = DIContainer()

    assert container.has(SomeClassWithoutDependencies) is True
    assert container.has(UsersRepository) is False


def test_it_reports_the_circular_dependency_path() -> None:
    container = DIContainer()

    with pytest.raises(NotFoundException, match="^Circular dependency: A -> B -> A$"):
        container.get(A)


def test_it_clears_the_stack_after_failed_resolution() -> None:
    container = DIContainer()

    with pytest.raises(NotFoundException):
        container.get(A)

    assert container._resolving == []
    assert isinstance(container.get(SomeClassWithoutDependencies), SomeClassWithoutDependencies)


def test_it_returns_false_for_circular_dependencies() -> None:
    container = DIContainer()

    assert container.has(A) is False


def test_it_reuses_the_singleton_instance() -> None:
    container = DIContainer()
    container.singleton(UsersRepository, InMemoryUsersRepository)

    repository = container.get(UsersRepository)

    assert isinstance(repository, InMemoryUsersRepository)
    assert container.get(UsersRepository) is repository


def test_it_creates_a_new_instance_for_each_class_binding_request() -> None:
    container = DIContainer()
    container.bind(UsersRepository, InMemoryUsersRepository)

    assert container.get(UsersRepository) is not container.get(UsersRepository)


def test_it_returns_true_for_a_resolvable_binding() -> None:
    container = DIContainer()
    container.bind(UsersRepository, InMemoryUsersRepository)

    assert container.has(UsersRepository) is True


def test_it_returns_false_for_a_binding_without_a_type_hint() -> None:
    container = DIContainer()
    container.bind(UsersRepository, ClassWithoutTypeHint)

    # has пытается создать объект, поэтому одной привязки недостаточно.
    assert container.has(UsersRepository) is False


def test_it_uses_the_default_to_break_an_optional_cycle() -> None:
    container = DIContainer()

    # Необязательную зависимость можно пропустить и использовать значение по умолчанию.
    assert container.get(OptionalA).b is None
    assert container.has(OptionalA) is True


def test_it_reports_a_missing_sqlite_connection_binding() -> None:
    container = DIContainer()

    with pytest.raises(NotFoundException, match=r"sqlite3[.]Connection"):
        container.get(SqliteUsersRepository)
