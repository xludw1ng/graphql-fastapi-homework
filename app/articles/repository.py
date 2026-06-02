from datetime import datetime, timezone
import sqlite3

from app.articles.models import ArticleRecord
from app.db import db_connection


def article_from_row(row: sqlite3.Row) -> ArticleRecord:
    return ArticleRecord(
        id=row["id"],
        title=row["title"],
        body=row["body"],
        author_username=row["author_username"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


def list_articles() -> list[ArticleRecord]:
    with db_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, title, body, author_username, created_at, updated_at
            FROM articles
            ORDER BY id DESC
            """
        ).fetchall()
    return [article_from_row(row) for row in rows]


def get_article_by_id(article_id: int) -> ArticleRecord | None:
    with db_connection() as connection:
        row = connection.execute(
            """
            SELECT id, title, body, author_username, created_at, updated_at
            FROM articles
            WHERE id = ?
            """,
            (article_id,),
        ).fetchone()
    return article_from_row(row) if row else None


def insert_article(title: str, body: str, author_username: str) -> ArticleRecord:
    now = datetime.now(timezone.utc).isoformat()
    with db_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO articles (title, body, author_username, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (title, body, author_username, now, now),
        )
        article_id = cursor.lastrowid

    if article_id is None:
        raise RuntimeError("Article was not created")

    article = get_article_by_id(article_id)
    if article is None:
        raise RuntimeError("Article was not created")
    return article


def update_article_record(
    article_id: int,
    title: str | None,
    body: str | None,
) -> ArticleRecord | None:
    existing = get_article_by_id(article_id)
    if existing is None:
        return None

    updated_title = existing.title if title is None else title
    updated_body = existing.body if body is None else body
    updated_at = datetime.now(timezone.utc).isoformat()

    with db_connection() as connection:
        connection.execute(
            """
            UPDATE articles
            SET title = ?, body = ?, updated_at = ?
            WHERE id = ?
            """,
            (updated_title, updated_body, updated_at, article_id),
        )

    return get_article_by_id(article_id)


def delete_article_record(article_id: int) -> bool:
    with db_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM articles WHERE id = ?",
            (article_id,),
        )
    return cursor.rowcount > 0
