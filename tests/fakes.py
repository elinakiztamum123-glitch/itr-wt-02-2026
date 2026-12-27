from blog.auth_token import AuthToken
from blog.exceptions import AuthTokenRepositoryException
from blog.post import Post
from blog.repositories.auth_tokens.interface import AuthTokensRepository
from blog.repositories.posts.interface import PostsRepository
from blog.uuid import UUID


class InMemoryAuthTokensRepository(AuthTokensRepository):
    def __init__(self) -> None:
        self.tokens: dict[str, AuthToken] = {}

    def save(self, auth_token: AuthToken) -> None:
        self.tokens[auth_token.token] = auth_token

    def get(self, token: str) -> AuthToken:
        if token not in self.tokens:
            raise AuthTokenRepositoryException(f"Cannot find token: {token}")
        return self.tokens[token]

    def delete(self, token: str) -> None:
        self.tokens.pop(token, None)


class InMemoryPostsRepository(PostsRepository):
    def __init__(self) -> None:
        self.posts: dict[UUID, Post] = {}

    def save(self, post: Post) -> None:
        self.posts[post.uuid] = post

    def get(self, uuid: UUID) -> Post | None:
        return self.posts.get(uuid)

    def delete(self, uuid: UUID) -> None:
        self.posts.pop(uuid, None)
