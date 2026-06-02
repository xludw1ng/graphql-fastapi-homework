from typing import Annotated, Any

from fastapi import Depends, Request, Response

from app.auth.security import get_current_user_from_token, oauth2_scheme


async def get_graphql_context(
    request: Request,
    response: Response,
    token: Annotated[str | None, Depends(oauth2_scheme)],
) -> dict[str, Any]:
    current_user = None
    if token:
        current_user = get_current_user_from_token(token)
    return {
        "request": request,
        "response": response,
        "current_user": current_user,
    }
