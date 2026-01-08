def on_message_ingest(message):
    print("HOOK ingest:", message.message_id)

def on_message_delete(message_id):
    print("HOOK delete:", message_id)

def on_moderation_action(action, target_id):
    print("HOOK moderation:", action, target_id)
