from django.urls import path
from .views import room, load_chat_history

urlpatterns = [
    path("room/<uuid:room_id>/", room, name="room"),
    path("history/<uuid:room_id>/", load_chat_history),
]
