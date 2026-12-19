import io
import json
import logging
from collections.abc import Iterator
from pathlib import Path
from wsgiref.util import setup_testing_defaults

import pytest

import bootstrap
from http_server import application, log_requests


@pytest.fixture
def logs_dir(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Path]:
    monkeypatch.setattr(bootstrap, "BASE_DIR", tmp_path)
    monkeypatch.setenv("LOG_TO_FILES", "1")
    monkeypatch.delenv("LOG_TO_CONSOLE", raising=False)
    monkeypatch.delenv("LOG_LEVEL", raising=False)
    logger = logging.getLogger("blog")
    monkeypatch.setattr(logger, "handlers", [])
    original_level = logger.level
    monkeypatch.setattr(logger, "propagate", False)
    try:
        yield tmp_path / "logs"
    finally:
        for handler in logger.handlers:
            handler.close()
        logger.setLevel(original_level)


@pytest.mark.parametrize(
    ("value", "expected"),
    [("1", True), ("true", True), ("YES", True), ("0", False), ("", False), ("off", False)],
)
def test_it_reads_env_flag(monkeypatch: pytest.MonkeyPatch, value: str, expected: bool) -> None:
    monkeypatch.setenv("LOG_TO_FILES", value)

    assert bootstrap.env_flag("LOG_TO_FILES") is expected


def test_it_defaults_missing_flag_to_false(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("LOG_TO_FILES", raising=False)

    assert bootstrap.env_flag("LOG_TO_FILES") is False


def test_it_separates_info_and_errors(logs_dir: Path) -> None:
    logger = bootstrap.build_logger()

    logger.info("Запрос принят")
    logger.error("Ошибка записи")

    main = (logs_dir / "blog.log").read_text(encoding="utf-8")
    errors = (logs_dir / "blog.error.log").read_text(encoding="utf-8")
    assert "Запрос принят" in main and "Ошибка записи" not in main
    assert "Ошибка записи" in errors and "Запрос принят" not in errors


def test_it_uses_a_null_handler_without_flags(
    monkeypatch: pytest.MonkeyPatch, logs_dir: Path
) -> None:
    monkeypatch.delenv("LOG_TO_FILES", raising=False)

    logger = bootstrap.build_logger()

    assert logger.level == logging.DEBUG
    assert len(logger.handlers) == 1
    assert isinstance(logger.handlers[0], logging.NullHandler)
    assert not logs_dir.exists()


@pytest.mark.parametrize(("level", "expected"), [("wArNiNg", False), ("info", True)])
def test_it_respects_log_level(
    monkeypatch: pytest.MonkeyPatch, logs_dir: Path, level: str, expected: bool
) -> None:
    monkeypatch.setenv("LOG_LEVEL", level)
    logger = bootstrap.build_logger()

    logger.info("info message")

    assert ("info message" in (logs_dir / "blog.log").read_text(encoding="utf-8")) is expected


def test_it_rejects_invalid_log_level(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LOG_LEVEL", "loud")

    with pytest.raises(ValueError, match="LOG_LEVEL"):
        bootstrap.build_logger()


def test_it_rotates_both_log_files(monkeypatch: pytest.MonkeyPatch, logs_dir: Path) -> None:
    monkeypatch.setattr(bootstrap, "LOG_MAX_BYTES", 200)
    monkeypatch.setattr(bootstrap, "LOG_BACKUP_COUNT", 2)
    logger = bootstrap.build_logger()

    for number in range(20):
        logger.info("Запрос %s", number)
        logger.error("Ошибка %s", number)

    for name in ("blog.log", "blog.error.log"):
        assert (logs_dir / f"{name}.1").is_file()
        assert (logs_dir / f"{name}.2").is_file()
        assert not (logs_dir / f"{name}.3").exists()


def test_it_closes_old_files_when_rebuilding_logger(logs_dir: Path) -> None:
    handlers = list(bootstrap.build_logger().handlers)
    assert len(handlers) == 2

    bootstrap.build_logger()

    for handler in handlers:
        assert isinstance(handler, logging.FileHandler)
        assert handler.stream is None


@pytest.mark.parametrize(
    ("method", "path", "code", "reason"),
    [
        ("GET", "/nope", 404, "Route not found: GET /nope"),
        ("POST", "/users/create", 400, "Cannot decode json body"),
    ],
)
def test_it_logs_http_responses(
    logs_dir: Path, method: str, path: str, code: int, reason: str
) -> None:
    app = log_requests(application, bootstrap.build_logger())
    environ = {"REQUEST_METHOD": method, "PATH_INFO": path}
    setup_testing_defaults(environ)
    environ["wsgi.input"] = io.BytesIO(b"{")
    environ["CONTENT_LENGTH"] = "1"
    statuses: list[str] = []

    def start_response(status: str, headers: list[tuple[str, str]]) -> None:
        statuses.append(status.split()[0])

    body = b"".join(app(environ, start_response))

    assert statuses == [str(code)]
    assert json.loads(body) == {"success": False, "reason": reason}
    log = (logs_dir / "blog.log").read_text(encoding="utf-8")
    assert f"INFO: {method} {path} {code}" in log
