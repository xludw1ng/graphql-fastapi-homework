import strawberry
from graphql import GraphQLError


def parse_article_id(article_id: strawberry.ID) -> int:
    try:
        value = int(str(article_id))
    except ValueError as exc:
        raise GraphQLError("Article id must be an integer") from exc
    if value < 1:
        raise GraphQLError("Article id must be positive")
    return value


def clean_required_text(value: str, field_name: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise GraphQLError(f"{field_name} must not be empty")
    return cleaned
