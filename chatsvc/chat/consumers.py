import json
from channels.generic.websocket import AsyncWebsocketConsumer
from asgiref.sync import sync_to_async
from django.utils import timezone


class ChatConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        self.room_id = self.scope["url_route"]["kwargs"]["room_id"]
        self.room_group_name = f"chat_{self.room_id}"

        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

        messages = await self.get_room_messages()
        for msg in messages:
            await self.send(text_data=json.dumps({
                "type": "message",
                "data": self.serialize_message(msg)
            }))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        action = data.get("action")

        # -------- SEND --------
        if action == "send":
            content = data.get("content")
            if not content:
                return

            message = await self.save_message(content)

            await self.channel_layer.group_send(self.room_group_name, {
                "type": "chat_message",
                "payload": self.serialize_message(message),
            })

        # -------- EDIT --------
        elif action == "edit":
            message_id = data.get("message_id")
            content = data.get("content")
            if not message_id or not content:
                return

            message = await self.edit_message(message_id, content)

            await self.channel_layer.group_send(self.room_group_name, {
                "type": "chat_edit",
                "payload": self.serialize_message(message),
            })

        # -------- DELETE --------
        elif action == "delete":
            message_id = data.get("message_id")
            if not message_id:
                return

            await self.soft_delete_message(message_id)

            await self.channel_layer.group_send(self.room_group_name, {
                "type": "chat_delete",
                "message_id": message_id,
            })

    # -------- GROUP EVENTS --------

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            "type": "message",
            "data": event["payload"]
        }))

    async def chat_edit(self, event):
        await self.send(text_data=json.dumps({
            "type": "edit",
            "data": event["payload"]
        }))

    async def chat_delete(self, event):
        await self.send(text_data=json.dumps({
            "type": "delete",
            "message_id": event["message_id"]
        }))

    # -------- DATABASE --------

    @sync_to_async
    def save_message(self, content):
        from .models import Message

        return Message.objects.create(
            room_id=self.room_id,
            sender_id=(
                str(self.scope["user"].id)
                if self.scope["user"].is_authenticated
                else "guest"
            ),
            content=content,
        )

    @sync_to_async
    def edit_message(self, message_id, content):
        from .models import Message

        msg = Message.objects.get(message_id=message_id)
        msg.content = content
        msg.metadata["edited"] = True
        msg.save(update_fields=["content", "metadata"])
        return msg

    @sync_to_async
    def soft_delete_message(self, message_id):
        from .models import Message, VISIBILITY_DELETED

        Message.objects.filter(message_id=message_id).update(
            visibility=VISIBILITY_DELETED,
            deleted_at=timezone.now()
        )

    @sync_to_async
    def get_room_messages(self):
        from .models import Message, VISIBILITY_ACTIVE

        return list(
            Message.objects.filter(
                room_id=self.room_id,
                visibility=VISIBILITY_ACTIVE
            ).order_by("created_at")
        )

    # -------- SERIALIZER --------

    def serialize_message(self, message):
        return {
            "message_id": str(message.message_id),
            "room_id": str(message.room_id),
            "sender_id": message.sender_id,
            "content": message.content,
            "visibility": message.visibility,
            "metadata": message.metadata,
            "timestamp": message.created_at.isoformat(),
        }
