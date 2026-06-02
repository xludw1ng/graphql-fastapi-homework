from strawberry.fastapi import GraphQLRouter

from app.graphql.context import get_graphql_context
from app.graphql.schema import schema


graphql_router = GraphQLRouter(schema, context_getter=get_graphql_context)
