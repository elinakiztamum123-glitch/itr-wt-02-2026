from typing import Iterable
from wsgiref.simple_server import make_server
from wsgiref.types import WSGIEnvironment, StartResponse

from blog.exceptions import HttpException
from blog.http.actions.action import Action
from blog.http.actions.users.create_user import CreateUser
from blog.http.actions.users.find_by_username import FindByUsername
from blog.http.request import Request
from blog.http.response import ErrorResponse
from bootstrap import build_container

container = build_container()

routes: dict[str, dict[str, type[Action]]] = {
    "GET": {
        "/users/show": FindByUsername
    },
    "POST": {
        "/users/create": CreateUser
    }
}

def application(environ: WSGIEnvironment, start_response: StartResponse) -> Iterable[bytes]:
    request = Request(environ)

    try:
        method = request.method()
        path = request.path()
    except HttpException as error:
        return ErrorResponse(str(error)).send(start_response)

    if method not in routes or path not in routes[method]:
        return ErrorResponse(f"Route not found: {method} {path}", status=404).send(start_response)

    try:
        action = container.get(routes[method][path])
        response = action.handle(request)
    except Exception as error:
        return ErrorResponse(str(error), status=500).send(start_response)

    return response.send(start_response)

if __name__ == "__main__":
    with make_server("0.0.0.0", 8000, application) as server:
        print("Сервер запущен: http://localhost:8000")
        server.serve_forever()
