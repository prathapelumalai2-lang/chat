from django.contrib import admin
from django.urls import path, include
import uuid
from django.shortcuts import redirect


def home(request):
    room_id = uuid.uuid4()
    return redirect("room", room_id=room_id)


urlpatterns = [
    path("", home, name="home"),
    path("admin/", admin.site.urls),
    path("chat/", include("chat.urls")),
]
