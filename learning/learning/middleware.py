from urllib.parse import parse_qs

from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import AccessToken


@database_sync_to_async
def _get_user(user_id):
    User = get_user_model()
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return AnonymousUser()
    return user if user.is_active else AnonymousUser()


def _extract_token(scope):
    """Read the access token from the Authorization header or ?token= query param."""
    headers = dict(scope.get("headers") or [])
    auth_header = headers.get(b"authorization")
    if auth_header:
        try:
            scheme, _, value = auth_header.decode("latin1").partition(" ")
            if scheme.lower() == "bearer" and value.strip():
                return value.strip()
        except UnicodeDecodeError:
            pass

    query_string = (scope.get("query_string") or b"").decode("latin1")
    token = parse_qs(query_string).get("token")
    if token:
        return token[0]
    return None


class JWTAuthMiddleware:
    """
    Authenticates WebSocket connections using a SimpleJWT access token.

    Accepts the token from either:
      - Header:  Authorization: Bearer <access_token>
      - Query:   ws://host/path/?token=<access_token>

    If no token (or an invalid token) is supplied, scope["user"] stays whatever
    the inner application set (AnonymousUser if there is no valid session).
    """

    def __init__(self, inner):
        self.inner = inner

    async def __call__(self, scope, receive, send):
        scope = dict(scope)
        token = _extract_token(scope)
        if token:
            user = await self._authenticate(token)
            if user is not None:
                scope["user"] = user
        return await self.inner(scope, receive, send)

    async def _authenticate(self, raw_token):
        try:
            validated = AccessToken(raw_token)
            user_id = validated.get("user_id")
        except TokenError:
            return None
        if user_id is None:
            return None
        return await _get_user(user_id)
