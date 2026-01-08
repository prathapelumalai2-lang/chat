from django.shortcuts import render
from django.http import JsonResponse
from .models import Message, VISIBILITY_ACTIVE


def room(request, room_id):
    return render(request, "chat/chat_room.html", {
        "room_id": room_id
    })


def load_chat_history(request, room_id):
    messages = Message.objects.filter(
        room_id=room_id,
        visibility=VISIBILITY_ACTIVE
    ).order_by("created_at")

    return JsonResponse([
        {
            "message_id": str(m.message_id),
            "content": m.content,
            "sender_id": m.sender_id,
            "timestamp": m.created_at.isoformat(),
        }
        for m in messages
    ], safe=False)
