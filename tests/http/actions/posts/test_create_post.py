import json
from datetime import UTC, datetime, timedelta

from blog.auth_token import AuthToken
from blog.http.actions.posts.create_post import CreatePost
from blog.http.auth.bearer_token_authentication import BearerTokenAuthentication
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from blog.uuid import UUID
from tests.fakes import InMemoryAuthTokensRepository, InMemoryPostsRepository
from tests.http.helpers import make_request

AUTH = {"Authorization": "Bearer good"}


def make_action(posts: InMemoryPostsRepository) -> tuple[CreatePost, User]:
    users = InMemoryUsersRepository()
    user = User.create_from("ivan", "secret", Name("Ivan", "Ivanov"))
    users.save(user)
    tokens = InMemoryAuthTokensRepository()
    tokens.save(AuthToken("good", user.uuid, datetime.now(UTC) + timedelta(days=1)))
    return CreatePost(posts, BearerTokenAuthentication(tokens, users)), user


def test_it_creates_post_for_authenticated_user() -> None:
    posts = InMemoryPostsRepository()
    action, user = make_action(posts)

    response = action.handle(
        make_request("POST", "/posts/create", body={"title": "T", "text": "X"}, headers=AUTH)
    )

    post_uuid = UUID(json.loads(response.body())["data"]["uuid"])
    assert posts.posts[post_uuid].user_uuid == user.uuid


def test_it_returns_401_without_token() -> None:
    action, _ = make_action(InMemoryPostsRepository())

    response = action.handle(
        make_request("POST", "/posts/create", body={"title": "T", "text": "X"})
    )

    assert response.status == 401


def test_it_returns_400_without_title() -> None:
    action, _ = make_action(InMemoryPostsRepository())

    response = action.handle(
        make_request("POST", "/posts/create", body={"text": "X"}, headers=AUTH)
    )

    assert response.status == 400
    assert json.loads(response.body())["reason"] == "No such field: title"
