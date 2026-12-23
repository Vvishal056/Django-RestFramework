import json
import logging
from datetime import datetime , timezone

from channels.generic.websocket import AsyncJsonWebsocketConsumer

logger = logging.getLogger(__name__)

def user_info(user):
    """small JSON-safe description of a user to send to clients"""
    return {
        "id": user.pk,
        "username": user.username,
        "role": getattr(user, "role", None),
    }


def room_group_name(room_name):
    """Channel-layer group name for a chat room."""
    return f"chat_{room_name}"


class ChatConsumer(AsyncJsonWebsocketConsumer):
    MAX_ROOM_NAME_LENGTH = 50
    MAX_MESSAGE_LENGTH = 1000
    CLOSE_CODE_LEFT = 4000

    async def connect(self):
        print(self.scope)
        self.user = self.scope.get("user")
        if self.user is None or not self.user.is_authenticated:
            await self.close(code = 4401)#unauthorize
            return
        self.room_name=self.scope.get('url_route').get('kwargs').get('room_name')

        self.room_group_name = room_group_name(self.room_name)

        await self.channel_layer.group_add(self.room_group_name,self.channel_name)
        await self.accept()

        logger.info("chat:user=%s joined room = %s",self.user.pk , self.channel_name)

        await self.send_json(
            {
                "type":"chat.joined",
                "room":self.room_name,
                "user":user_info(self.user),
            }
        )

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type":"chat.user_joined",
                "user":user_info(self.user),
                "sender":self.channel_name,
            }
        )

    async def _leave_room(self, close_code=None):
        """
        Remove this socket from the room group and announce the departure.

        Safe to call more than once: ``disconnect`` runs after an API/websocket
        initiated leave, and this guard stops the ``chat.user_left`` event from
        being broadcast twice.
        """
        if getattr(self, "_left", False):
            return False
        room_group_name = getattr(self, "room_group_name", None)
        if not room_group_name:
            return False
        self._left = True

        await self.channel_layer.group_discard(room_group_name, self.channel_name)
        await self.channel_layer.group_send(
            room_group_name,
            {
                "type": "chat.user_left",
                "user": user_info(self.user),
            },
        )

        logger.info(
            "chat:user=%s left room=%s code=%s",
            self.user.pk,
            self.room_name,
            close_code,
        )
        return True

    async def disconnect(self, close_code):
        await self._leave_room(close_code)

    async def chat_leave(self, event):
        """
        Handle an API-triggered leave for this user: notify the client and
        close its WebSocket. Other users in the room are ignored.
        """
        if event.get("user_id") != self.user.pk:
            return
        await self.send_json({"type": "chat.left", "room": self.room_name})
        await self._leave_room()
        await self.close(code=self.CLOSE_CODE_LEFT)

    async def chat_user_joined(self, event):
        if event.get("sender")==self.channel_name:
            return
        await self.send_json({"type":"chat.user_joined","user":event["user"]})

    async def chat_user_left(self,event):
        await self.send_json({"type":"chat.user_left","user":event["user"]})



    # receive sms
    async def receive_json(self,content,**kwargs):
        message = content.get("message")

        if not isinstance(message,str):
            return

        message = message.strip()

        if not message:
            return

        if len(message)> self.MAX_MESSAGE_LENGTH:
            await self.send_json(
                {
                    "type":"chat.error",
                    "message":"Message is too long"
                }
            )
            return

        await self.channel_layer.group_send(
            self.room_group_name,{
                "type":"chat.message",
                "message":message,
                "user":user_info(self.user),
            },
       )

    async def chat_message(self,event):

        await self.send_json({
            "type":"chat.message",
            "message":event["message"],
            "user":event["user"],
        })

