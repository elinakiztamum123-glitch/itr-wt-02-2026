import json
from typing import Any
from urllib.parse import parse_qs

from blog.exceptions import HttpException


class Request:
    def __init__(self, environ: dict[str, Any]) -> None:
        self._environ = environ
        self._body: bytes | None = None

    def method(self) -> str:
        if "REQUEST_METHOD" not in self._environ:
            raise HttpException("Cannot get method from the request")
        return self._environ["REQUEST_METHOD"]

    def path(self) -> str:
        if "PATH_INFO" not in self._environ:
            raise HttpException("Cannot get path from the request")
        return self._environ["PATH_INFO"]

    def query(self, param: str) -> str:
        params = parse_qs(self._environ.get("QUERY_STRING", ""), keep_blank_values=True)

        if param not in params:
            raise HttpException(f"No such query param in the request: {param}")

        value = params[param][0].strip()
        if not value:
            raise HttpException(f"Empty query param in the request: {param}")

        return value

    def header(self, header: str) -> str:
        key = "HTTP_" + header.upper().replace("-", "_")

        if key not in self._environ:
            raise HttpException(f"No such header in the request: {header}")

        value = self._environ[key].strip()
        if not value:
            raise HttpException(f"Empty header in the request: {header}")

        return value

    def json_body(self) -> dict[str, Any]:
        try:
            data = json.loads(self._read_body())
        except (json.JSONDecodeError, UnicodeDecodeError):
            raise HttpException("Cannot decode json body") from None

        if not isinstance(data, dict):
            raise HttpException("Not an object in json body")

        return data

    def json_body_field(self, field: str) -> Any:
        data = self.json_body()

        if field not in data:
            raise HttpException(f"No such field: {field}")

        value = data[field]
        if value is None or (isinstance(value, str) and not value.strip()):
            raise HttpException(f"Empty field: {field}")

        return value

    def json_body_string(self, field: str) -> str:
        value = self.json_body_field(field)
        if not isinstance(value, str):
            raise HttpException(f"Expected a string for field: {field}")
        return value

    def _read_body(self) -> bytes:
        if self._body is None:
            try:
                length = int(self._environ.get("CONTENT_LENGTH") or 0)
            except ValueError:
                length = 0
            self._body = self._environ["wsgi.input"].read(length) if length > 0 else b""
        return self._body
