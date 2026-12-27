import logging
from collections.abc import Callable, Iterable
from types import TracebackType
from wsgiref.simple_server import make_server
from wsgiref.types import StartResponse, WSGIApplication, WSGIEnvironment

from blog.exceptions import HttpException
from blog.http.actions.action import Action
from blog.http.actions.auth.login import Login
from blog.http.actions.auth.logout import Logout
from blog.http.actions.posts.create_post import CreatePost
from blog.http.actions.posts.delete_post import DeletePost
from blog.http.actions.users.create_user import CreateUser
from blog.http.actions.users.delete_user import DeleteUser
from blog.http.actions.users.find_by_username import FindByUsername
from blog.http.request import Request
from blog.http.response import ErrorResponse
from bootstrap import build_container

container = build_container()
logger = container.get(logging.Logger)

routes: dict[str, dict[str, type[Action]]] = {
    "DELETE": {"/users/delete": DeleteUser, "/posts/delete": DeletePost},
    "GET": {"/users/show": FindByUsername},
    "POST": {
        "/users/create": CreateUser,
        "/login": Login,
        "/logout": Logout,
        "/posts/create": CreatePost,
    },
}


def application(environ: WSGIEnvironment, start_response: StartResponse) -> Iterable[bytes]:
    request = Request(environ)

    try:
        method = request.method()
        path = request.path()
    except HttpException as error:
        logger.warning(str(error))
        return ErrorResponse(str(error)).send(start_response)

    action_type = routes.get(method, {}).get(path)
    if action_type is None:
        allowed = [verb for verb, paths in routes.items() if path in paths]
        if allowed:
            return ErrorResponse(f"Method not allowed: {method} {path}", status=405).send(
                start_response, (("Allow", ", ".join(allowed)),)
            )
        return ErrorResponse(f"Route not found: {method} {path}", status=404).send(start_response)

    try:
        action = container.get(action_type)
        response = action.handle(request)
    except Exception:
        logger.exception("Unhandled error")
        # Внутренние детали остаются в журнале. Для отладки нужен доступ к нему.
        return ErrorResponse("Internal server error", status=500).send(start_response)

    return response.send(start_response)


def log_requests(app: WSGIApplication, logger: logging.Logger) -> WSGIApplication:
    def wrapped(environ: WSGIEnvironment, start_response: StartResponse) -> Iterable[bytes]:
        def log_status(
            status: str,
            headers: list[tuple[str, str]],
            exc_info: tuple[type[BaseException], BaseException, TracebackType] | None = None,
        ) -> Callable[[bytes], None]:
            write = (
                start_response(status, headers)
                if exc_info is None
                else start_response(status, headers, exc_info)
            )
            logger.info(
                "%s %s %s",
                environ.get("REQUEST_METHOD", "-"),
                environ.get("PATH_INFO", "-"),
                status.split()[0],
            )
            return write

        return app(environ, log_status)

    return wrapped


if __name__ == "__main__":
    with make_server("0.0.0.0", 8000, log_requests(application, logger)) as server:
        print("Сервер запущен: http://localhost:8000")
        server.serve_forever()
