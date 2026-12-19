"""
Project level helpers for pushing real-time notifications over Channels.

Notifications are targeted: every authenticated WebSocket client joins a group
named after its own user id (``user_<id>``), so a notification sent with
``send_notification(user_id, payload)`` is delivered only to the connections
belonging to that user.
"""

import asyncio
import json
import logging

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

logger = logging.getLogger(__name__)


def user_group_name(user_id):
    """Name of the channel layer group that holds every socket of a user."""
    return f"user_{user_id}"


def send_notification(user_id, payload):
    """
    Send ``payload`` (a JSON object, or a JSON string) to every WebSocket
    connection that ``user_id`` currently has open.

    A failing channel layer (for example Redis being down) must never break the
    request that triggered the notification, so errors are logged and swallowed.
    """
    if user_id is None:
        logger.warning("send_notification called without a user_id, dropping payload")
        return

    if isinstance(payload, str):
        payload = json.loads(payload)

    channel_layer = get_channel_layer()
    if channel_layer is None:
        logger.warning("No channel layer configured, dropping notification for user %s", user_id)
        return

    async def _send():
        try:
            await channel_layer.group_send(
                user_group_name(user_id),
                {
                    # ``type`` selects the consumer method: NotificationConsumer.notification
                    "type": "notification",
                    "payload": payload,
                },
            )
        except Exception:
            logger.exception("Failed to send notification to user %s", user_id)

    logger.info("Sending notification to user %s (group %s)", user_id, user_group_name(user_id))

    try:
        asyncio.get_running_loop()
    except RuntimeError:
        # Normal (sync) path: signals, views, serializers, shell, admin...
        async_to_sync(_send)()
    else:
        # Already inside an event loop (async view): schedule the send on it.
        asyncio.create_task(_send())


def notify_client_created(client):
    """
    Notify the user who created a new Client in the generic app.
    """
    if client.created_by_id is None:
        logger.warning(
            "Client %s has no created_by user, skipping creation notification",
            client.id,
        )
        return

    send_notification(
        client.created_by_id,
        {
            "type": "client_created",
            "message": f"New client '{client.name}' has been created.",
            "client": {
                "id": client.id,
                "name": client.name,
                "email": client.email,
                "phone": client.phone,
                "created_at": client.created_at.isoformat() if client.created_at else None,
            },
        },
    )
