from blog.exceptions import AuthException, HttpException, InvalidArgumentException
from blog.http.actions.action import Action
from blog.http.auth.authentication import TokenAuthentication
from blog.http.request import Request
from blog.http.response import ErrorResponse, Response, SuccessfulResponse
from blog.repositories.posts.interface import PostsRepository
from blog.uuid import UUID


class DeletePost(Action):
    def __init__(self, auth: TokenAuthentication, posts: PostsRepository) -> None:
        self._auth = auth
        self._posts = posts

    def handle(self, request: Request) -> Response:
        try:
            user = self._auth.user(request)
        except AuthException as error:
            return ErrorResponse(str(error), status=401)

        try:
            uuid = UUID(request.query("uuid"))
        except (HttpException, InvalidArgumentException) as error:
            return ErrorResponse(str(error))

        post = self._posts.get(uuid)
        if post is None:
            return ErrorResponse(f"Post not found: {uuid}", status=404)
        if post.user_uuid != user.uuid:
            return ErrorResponse("Only the author can delete this post", status=403)

        self._posts.delete(uuid)
        return SuccessfulResponse()
