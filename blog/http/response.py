import json
from abc import ABC, abstractmethod
from http import HTTPStatus
from typing import Any
from wsgiref.types import StartResponse


class Response(ABC):
    SUCCESS: bool = True
    status: int = 200

    def body(self) -> bytes:
        data = {"success": self.SUCCESS} | self.payload()
        return json.dumps(data, ensure_ascii=False).encode("utf-8")

    # send уже собирает HTTP-заголовки, поэтому здесь удобно добавить Allow.
    # Так ErrorResponse отвечает только за статус и содержимое ошибки.
    def send(
        self, start_response: StartResponse, extra_headers: tuple[tuple[str, str], ...] = ()
    ) -> list[bytes]:
        body = self.body()
        start_response(
            f"{self.status} {HTTPStatus(self.status).phrase}",
            [
                ("Content-Type", "application/json; charset=utf-8"),
                ("Content-Length", str(len(body))),
                *extra_headers,
            ],
        )
        return [body]

    @abstractmethod
    def payload(self) -> dict[str, Any]: ...


class SuccessfulResponse(Response):
    SUCCESS = True

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data = data or {}

    def payload(self) -> dict[str, Any]:
        return {"data": self._data}


class ErrorResponse(Response):
    SUCCESS = False

    def __init__(self, reason: str = "Something goes wrong", status: int = 400) -> None:
        self._reason = reason
        self.status = status

    def payload(self) -> dict[str, Any]:
        return {"reason": self._reason}
