from abc import ABC, abstractmethod

from blog.http.request import Request
from blog.http.response import Response


class Action(ABC):
    @abstractmethod
    def handle(self, request: Request) -> Response: ...
