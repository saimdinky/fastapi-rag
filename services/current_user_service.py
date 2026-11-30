
from fastapi import Request


async def get_current_user(request: Request):
    hasCurrentUser = hasattr(request.state, 'current_user')
    if hasCurrentUser:
        return request.state.current_user
    return None
