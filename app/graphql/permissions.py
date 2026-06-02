import strawberry
from graphql import GraphQLError

from app.articles.models import ArticleRecord
from app.auth.schemas import User, UserInDB


def current_user_from_info(info: strawberry.Info) -> UserInDB:
    user = info.context.get("current_user")
    if user is None:
        raise GraphQLError("Authentication required: pass Authorization Bearer token")
    return user


def require_permission(user: User, permission: str) -> None:
    if permission not in user.permissions:
        raise GraphQLError(f"Permission denied: {permission} required")


def require_article_owner_or_permission(
    user: User,
    article: ArticleRecord,
    own_permission: str,
    any_permission: str,
) -> None:
    if article.author_username == user.username:
        require_permission(user, own_permission)
        return
    require_permission(user, any_permission)
