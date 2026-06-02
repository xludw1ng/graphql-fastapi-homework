import strawberry

from app.articles.models import ArticleRecord


@strawberry.type
class Article:
    id: strawberry.ID
    title: str
    body: str
    author_username: str
    created_at: str
    updated_at: str


@strawberry.input
class ArticleCreateInput:
    title: str
    body: str


@strawberry.input
class ArticleUpdateInput:
    title: str | None = None
    body: str | None = None


def article_from_record(record: ArticleRecord) -> Article:
    return Article(
        id=strawberry.ID(str(record.id)),
        title=record.title,
        body=record.body,
        author_username=record.author_username,
        created_at=record.created_at,
        updated_at=record.updated_at,
    )
