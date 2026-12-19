import logging

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from drf_spectacular.utils import OpenApiTypes, extend_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .consumer import room_group_name

logger = logging.getLogger(__name__)


class LeaveChatView(APIView):
    """
    Leave a chat room and disconnect the caller's WebSocket from it.

    The HTTP request does not touch the WebSocket directly. Instead it sends a
    ``chat.leave`` event to the room group; every socket belonging to
    ``request.user`` then notifies its client (``chat.left``), removes itself
    from the group, broadcasts ``chat.user_left`` and closes with code 4000.
    """

    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=None,
        responses={200: OpenApiTypes.OBJECT, 401: OpenApiTypes.OBJECT, 503: OpenApiTypes.OBJECT},
    )
    def post(self, request, room_name):
        channel_layer = get_channel_layer()
        if channel_layer is None:
            return Response(
                {"message": "Chat service is unavailable."},
                status=503,
            )

        try:
            async_to_sync(channel_layer.group_send)(
                room_group_name(room_name),
                {
                    "type": "chat.leave",
                    "user_id": request.user.pk,
                },
            )
        except Exception:
            logger.exception(
                "Failed to send leave event for user=%s room=%s",
                request.user.pk,
                room_name,
            )
            return Response(
                {"message": "Could not leave the chat right now."},
                status=503,
            )

        return Response(
            {
                "message": "Left the chat room and disconnected.",
                "room": room_name,
            },
            status=200,
        )
