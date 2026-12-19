from asgiref.sync import sync_to_async
from channels.testing import WebsocketCommunicator
from django.contrib.auth import get_user_model
from django.test import TransactionTestCase, override_settings
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from learning.asgi import application

TEST_CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels.layers.InMemoryChannelLayer",
    },
}


@override_settings(CHANNEL_LAYERS=TEST_CHANNEL_LAYERS)
class LeaveChatApiTests(TransactionTestCase):
    def setUp(self):
        User = get_user_model()
        self.alice = User.objects.create_user(
            username="alice",
            email="alice@example.com",
            password="pass12345",
            role="admin",
        )
        self.bob = User.objects.create_user(
            username="bob",
            email="bob@example.com",
            password="pass12345",
            role="doctor",
        )

    def _token(self, user):
        return str(RefreshToken.for_user(user).access_token)

    def _url(self, room_name, user):
        return f"/ws/chat/{room_name}/?token={self._token(user)}"

    async def test_leave_api_disconnects_websocket_and_notifies_room(self):
        alice = WebsocketCommunicator(application, self._url("team-alpha", self.alice))
        bob = WebsocketCommunicator(application, self._url("team-alpha", self.bob))
        try:
            connected, _ = await alice.connect()
            self.assertTrue(connected)
            joined = await alice.receive_json_from()
            self.assertEqual(joined["type"], "chat.joined")

            connected, _ = await bob.connect()
            self.assertTrue(connected)
            joined = await bob.receive_json_from()
            self.assertEqual(joined["type"], "chat.joined")
            user_joined = await alice.receive_json_from()
            self.assertEqual(user_joined["type"], "chat.user_joined")

            client = APIClient()
            response = await sync_to_async(client.post)(
                "/chat/rooms/team-alpha/leave/",
                {},
                format="json",
                HTTP_AUTHORIZATION=f"Bearer {self._token(self.alice)}",
            )
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.data["room"], "team-alpha")

            left = await alice.receive_json_from()
            self.assertEqual(left, {"type": "chat.left", "room": "team-alpha"})
            close_event = await alice.receive_output()
            self.assertEqual(close_event["type"], "websocket.close")
            self.assertEqual(close_event["code"], 4000)

            user_left = await bob.receive_json_from()
            self.assertEqual(user_left["type"], "chat.user_left")
            self.assertEqual(user_left["user"]["username"], "alice")
        finally:
            await alice.disconnect()
            await bob.disconnect()

    async def test_leave_api_requires_authentication(self):
        client = APIClient()
        response = await sync_to_async(client.post)(
            "/chat/rooms/team-alpha/leave/",
            {},
            format="json",
        )
        self.assertEqual(response.status_code, 401)
