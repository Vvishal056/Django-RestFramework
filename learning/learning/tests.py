from channels.testing import WebsocketCommunicator
from django.contrib.auth import get_user_model
from django.test import TransactionTestCase, override_settings
from rest_framework_simplejwt.tokens import RefreshToken

from learning.asgi import application

TEST_CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels.layers.InMemoryChannelLayer",
    },
}


@override_settings(CHANNEL_LAYERS=TEST_CHANNEL_LAYERS)
class ChatConsumerTests(TransactionTestCase):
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
        self.carol = User.objects.create_user(
            username="carol",
            email="carol@example.com",
            password="pass12345",
            role="admin",
        )

    def _token(self, user):
        return str(RefreshToken.for_user(user).access_token)

    def _url(self, room_name, user=None):
        url = f"/ws/chat/{room_name}/"
        if user is not None:
            url += f"?token={self._token(user)}"
        return url

    async def test_users_in_same_group_receive_messages(self):
        alice = WebsocketCommunicator(application, self._url("team-alpha", self.alice))
        bob = WebsocketCommunicator(application, self._url("team-alpha", self.bob))
        try:
            for client in (alice, bob):
                connected, _ = await client.connect()
                self.assertTrue(connected)
                await client.receive_json_from()

            await alice.send_json_to({"message": "hello team"})

            alice_event = await alice.receive_json_from()
            bob_event = await bob.receive_json_from()
            for event in (alice_event, bob_event):
                self.assertEqual(event["type"], "chat_message")
                self.assertEqual(event["room"], "team-alpha")
                self.assertEqual(event["message"], "hello team")
                self.assertEqual(event["sender"], "alice")
                self.assertEqual(event["sender_id"], self.alice.id)
                self.assertIn("message_id", event)
                self.assertIn("sent_at", event)
            self.assertEqual(alice_event["message_id"], bob_event["message_id"])
        finally:
            await alice.disconnect()
            await bob.disconnect()

    async def test_users_in_other_groups_do_not_receive_messages(self):
        alice = WebsocketCommunicator(application, self._url("team-alpha", self.alice))
        bob = WebsocketCommunicator(application, self._url("team-beta", self.bob))
        try:
            for client in (alice, bob):
                connected, _ = await client.connect()
                self.assertTrue(connected)
                await client.receive_json_from()

            await alice.send_json_to({"message": "private to alpha"})

            event = await alice.receive_json_from()
            self.assertEqual(event["message"], "private to alpha")
            self.assertTrue(await bob.receive_nothing(timeout=0.2))
        finally:
            await alice.disconnect()
            await bob.disconnect()

    async def test_invalid_payload_returns_error_without_broadcast(self):
        alice = WebsocketCommunicator(application, self._url("team-alpha", self.alice))
        bob = WebsocketCommunicator(application, self._url("team-alpha", self.bob))
        try:
            for client in (alice, bob):
                connected, _ = await client.connect()
                self.assertTrue(connected)
                await client.receive_json_from()

            await alice.send_json_to({"message": "   "})

            error = await alice.receive_json_from()
            self.assertEqual(error["type"], "error")
            self.assertEqual(error["code"], "invalid_message")
            self.assertTrue(await bob.receive_nothing(timeout=0.2))
        finally:
            await alice.disconnect()
            await bob.disconnect()

    async def test_auto_role_group_connects_similar_users(self):
        alice = WebsocketCommunicator(application, self._url_no_room(self.alice))
        carol_ws = WebsocketCommunicator(application, self._url_no_room(self.carol))
        bob = WebsocketCommunicator(application, self._url_no_room(self.bob))
        try:
            for client in (alice, carol_ws, bob):
                connected, _ = await client.connect()
                self.assertTrue(connected)
                joined = await client.receive_json_from()
                self.assertEqual(joined["type"], "connection_established")
                self.assertTrue(joined["auto_group"])

            await alice.send_json_to({"message": "admins only"})

            alice_event = await alice.receive_json_from()
            carol_event = await carol_ws.receive_json_from()
            for event in (alice_event, carol_event):
                self.assertEqual(event["room"], "admin")
                self.assertEqual(event["message"], "admins only")
                self.assertEqual(event["sender"], "alice")
            self.assertTrue(await bob.receive_nothing(timeout=0.2))
        finally:
            await alice.disconnect()
            await carol_ws.disconnect()
            await bob.disconnect()

    def _url_no_room(self, user):
        return f"/ws/chat/?token={self._token(user)}"

    async def test_anonymous_connection_is_rejected(self):
        anonymous = WebsocketCommunicator(application, self._url("team-alpha"))
        try:
            connected, _ = await anonymous.connect()
            self.assertTrue(connected)
            event = await anonymous.receive_json_from()
            self.assertEqual(event["type"], "error")
            self.assertEqual(event["code"], "authentication_required")
        finally:
            await anonymous.disconnect()
