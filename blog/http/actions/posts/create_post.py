from blog.exceptions import AuthException, HttpException
from blog.http.actions.action import Action
from blog.http.auth.authentication import TokenAuthentication
from blog.http.request import Request
from blog.http.response import ErrorResponse, Response, SuccessfulResponse
from blog.post import Post
from blog.repositories.posts.interface import PostsRepository
from blog.uuid import UUID


class CreatePost(Action):
    def __init__(
        self,
        posts_repository: PostsRepository,
        authentication: TokenAuthentication,
    ) -> None:
        self._posts_repository = posts_repository
        self._authentication = authentication

    def handle(self, request: Request) -> Response:
        try:
            user = self._authentication.user(request)
        except AuthException as error:
            return ErrorResponse(str(error), status=401)

        try:
            post = Post(
                UUID.random(),
                user.uuid,
                request.json_body_string("title"),
                request.json_body_string("text"),
            )
        except HttpException as error:
            return ErrorResponse(str(error))

        self._posts_repository.save(post)

        return SuccessfulResponse({"uuid": str(post.uuid)})
