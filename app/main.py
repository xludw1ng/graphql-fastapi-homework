from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.auth.router import auth_router, users_router
from app.db import init_db
from app.graphql.router import graphql_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="FastAPI GraphQL CRUD example",
        description="GraphQL CRUD for articles with JWT access-token permissions.",
        lifespan=lifespan,
    )
    app.include_router(auth_router)
    app.include_router(users_router)
    app.include_router(graphql_router, prefix="/graphql")

    @app.get("/health", tags=["health"])
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
