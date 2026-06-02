from dataclasses import dataclass


@dataclass(frozen=True)
class ArticleRecord:
    id: int
    title: str
    body: str
    author_username: str
    created_at: str
    updated_at: str
