import os

# Django settings module
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "chatsvc.settings")

import django
django.setup()  # ✅ REQUIRED for Channels

from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import chat.routing


application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": AuthMiddlewareStack(
        URLRouter(
            chat.routing.websocket_urlpatterns
        )
    ),
})
