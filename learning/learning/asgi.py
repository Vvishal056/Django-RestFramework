"""
ASGI config for learning project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application
from channels.auth import AuthMiddlewareStack
from channels.routing import ProtocolTypeRouter, URLRouter

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'learning.settings')

# Initialise Django before importing anything that touches the app registry.
django_asgi_app = get_asgi_application()

from learning.middleware import JWTAuthMiddleware  # noqa: E402
from learning.routing import websocket_urlpatterns  # noqa: E402

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    # AuthMiddlewareStack populates scope["user"] from the Django session cookie,
    # then JWTAuthMiddleware overrides it when a valid SimpleJWT access token is
    # provided via `Authorization: Bearer <token>` header or `?token=<token>`.
    # Note: AllowedHostsOriginValidator is intentionally omitted so non-browser
    # clients (Postman, wscat, CLI tools) that send no Origin header can connect.
    "websocket": AuthMiddlewareStack(
        JWTAuthMiddleware(
            URLRouter(websocket_urlpatterns)
        )
    ),
})
