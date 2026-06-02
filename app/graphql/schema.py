import strawberry
from graphql import GraphQLError

from app.articles.repository import (
    delete_article_record,
    get_article_by_id,
    insert_article,
    list_articles,
    update_article_record,
)
from app.graphql.permissions import (
    current_user_from_info,
    require_article_owner_or_permission,
    require_permission,
)
from app.graphql.types import (
    Article,
    ArticleCreateInput,
    ArticleUpdateInput,
    article_from_record,
)
from app.graphql.utils import clean_required_text, parse_article_id


@strawberry.type
class Query:
    @strawberry.field
    async def articles(self, info: strawberry.Info) -> list[Article]:
        user = current_user_from_info(info)
        require_permission(user, "articles:read")
        return [article_from_record(article) for article in list_articles()]

    @strawberry.field
    async def article(
        self,
        info: strawberry.Info,
        article_id: strawberry.ID,
    ) -> Article | None:
        user = current_user_from_info(info)
        require_permission(user, "articles:read")

        article = get_article_by_id(parse_article_id(article_id))
        return article_from_record(article) if article else None


@strawberry.type
class Mutation:
    @strawberry.mutation
    async def create_article(
        self,
        info: strawberry.Info,
        data: ArticleCreateInput,
    ) -> Article:
        user = current_user_from_info(info)
        require_permission(user, "articles:create")

        title = clean_required_text(data.title, "title")
        body = clean_required_text(data.body, "body")
        article = insert_article(title, body, user.username)
        return article_from_record(article)

    @strawberry.mutation
    async def update_article(
        self,
        info: strawberry.Info,
        article_id: strawberry.ID,
        data: ArticleUpdateInput,
    ) -> Article:
        user = current_user_from_info(info)
        parsed_article_id = parse_article_id(article_id)
        existing = get_article_by_id(parsed_article_id)
        if existing is None:
            raise GraphQLError("Article not found")

        require_article_owner_or_permission(
            user,
            existing,
            own_permission="articles:update:own",
            any_permission="articles:update:any",
        )

        title = None
        body = None
        if data.title is not None:
            title = clean_required_text(data.title, "title")
        if data.body is not None:
            body = clean_required_text(data.body, "body")
        if title is None and body is None:
            raise GraphQLError("At least one field must be provided")

        article = update_article_record(parsed_article_id, title, body)
        if article is None:
            raise GraphQLError("Article not found")
        return article_from_record(article)

    @strawberry.mutation
    async def delete_article(
        self,
        info: strawberry.Info,
        article_id: strawberry.ID,
    ) -> bool:
        user = current_user_from_info(info)
        parsed_article_id = parse_article_id(article_id)
        existing = get_article_by_id(parsed_article_id)
        if existing is None:
            raise GraphQLError("Article not found")

        require_article_owner_or_permission(
            user,
            existing,
            own_permission="articles:delete:own",
            any_permission="articles:delete:any",
        )
        return delete_article_record(parsed_article_id)


schema = strawberry.Schema(query=Query, mutation=Mutation)
