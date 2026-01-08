import uuid
from django.db import models

VISIBILITY_ACTIVE = "active"
VISIBILITY_DELETED = "deleted"

VISIBILITY_CHOICES = (
    (VISIBILITY_ACTIVE, "Active"),
    (VISIBILITY_DELETED, "Deleted"),
)


class Message(models.Model):
    message_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    # Chat room
    room_id = models.UUIDField(db_index=True)

    # User id from Auth service
    sender_id = models.CharField(max_length=100, db_index=True)

    content = models.TextField()

    # PDF-required field (moderation, reactions, flags)
    metadata = models.JSONField(default=dict, blank=True)

    # Soft delete
    visibility = models.CharField(
        max_length=16,
        choices=VISIBILITY_CHOICES,
        default=VISIBILITY_ACTIVE
    )

    created_at = models.DateTimeField(auto_now_add=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "chat_message"
        ordering = ["created_at"]
        indexes = [
            models.Index(fields=["room_id", "created_at"]),
        ]

    def soft_delete(self):
        self.visibility = VISIBILITY_DELETED
        self.deleted_at = models.functions.Now()
        self.save(update_fields=["visibility", "deleted_at"])
