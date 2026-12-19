import pytest

from blog.commands.arguments import Arguments
from blog.exceptions import ArgumentException


def test_it_throws_an_exception_when_argument_is_absent() -> None:
    arguments = Arguments({})

    with pytest.raises(ArgumentException, match="No such argument: some_key"):
        arguments.get("some_key")


@pytest.mark.parametrize(
    ("input_value", "expected_value"),
    [
        ("some_string", "some_string"),
        (" some_string", "some_string"),
        (" some_string ", "some_string"),
        (123, "123"),
        (12.3, "12.3"),
        (0, "0"),
    ],
)
def test_it_returns_argument_value_by_name(input_value: object, expected_value: str) -> None:
    arguments = Arguments({"some_key": input_value})

    assert arguments.get("some_key") == expected_value


def test_it_skips_empty_values() -> None:
    arguments = Arguments({"some_key": "   "})

    with pytest.raises(ArgumentException):
        arguments.get("some_key")


def test_it_parses_argv() -> None:
    arguments = Arguments.from_argv(["username=ivan", "garbage", "password=a=b"])

    assert arguments.get("username") == "ivan"
    assert arguments.get("password") == "a=b"


def test_it_returns_default_for_missing_argument() -> None:
    arguments = Arguments({})

    result = arguments.get("missing", default="x")

    assert result == "x"


def test_it_prefers_existing_argument_to_default() -> None:
    arguments = Arguments({"name": "Ivan"})

    result = arguments.get("name", default="x")

    assert result == "Ivan"


def test_it_keeps_zero_and_skips_empty_argv_values() -> None:
    arguments = Arguments.from_argv(["n=0", "e="])

    assert arguments.get("n") == "0"
    with pytest.raises(ArgumentException):
        arguments.get("e")
