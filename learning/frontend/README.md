# Channels Chat — React frontend

A small React (Vite) UI for the `ChatConsumer` in `learning/consumer.py`:

- **Login** against `POST /auth/login/` (SimpleJWT) and stores the access token.
- **Chat** over `ws/chat/<room>/?token=<access_token>`, rendering every event the
  consumer emits: `chat.joined`, `chat.user_joined`, `chat.user_left`,
  `chat.message`, `chat.left`, `chat.error`.
- **Leave room** via `POST /chat/rooms/<room>/leave/`, which makes the consumer
  broadcast `chat.left` and close the socket with code `4000`.

## Run it

Requirements: Node 20.19+ (or 22.12+), and the Django backend on `:8000` with
**Redis running** (the channel layer needs it).

```bash
# terminal 1 — backend
python3 manage.py runserver 8000

# terminal 2 — frontend
cd frontend
npm install
npm run dev          # http://localhost:5173
```

Open http://localhost:5173, sign in with a Django user, type a room name (for
example `general`) and join. Open a second browser/incognito window with
another account and join the same room to see messages arrive live.

## How it talks to Django

`vite.config.js` proxies `/auth`, `/chat` and `/ws` to `127.0.0.1:8000`, so the
browser only talks to `localhost:5173` and **no CORS/CSRF changes are needed in
Django**.

To point the app at a different backend (or a deployed one), create
`frontend/.env.local`:

```bash
VITE_API_BASE=https://api.example.com
VITE_WS_BASE=wss://api.example.com
VITE_BACKEND_ORIGIN=https://api.example.com   # dev proxy target
```

If you bypass the proxy, the Django side needs `django-cors-headers` (and
`ALLOWED_HOSTS` updated) for the browser to reach it directly.

## Files

```
src/
  App.jsx                     session restore + login/chat switch
  components/Login.jsx        username/password form
  components/ChatRoom.jsx     sidebar (join/leave), chat view, composer
  components/MessageList.jsx  bubbles, join/leave notices, errors
  lib/api.js                  login, leave, JWT helpers, socket URL
  lib/useChatSocket.js        WebSocket lifecycle + protocol mapping
  lib/ui.js                   initials / time / label helpers
```

## Auth flow

1. `POST /auth/login/` returns `access_token` (15 min) and `refresh_token` (1 day).
2. The frontend stores both. Whenever the access token is expired or within
   20 s of expiring — on page load, before joining a room, on rejoin, or after
   a rejected socket — it calls `POST /auth/refresh/` with the refresh token
   and gets a fresh access token, then retries. Concurrent refreshes are
   deduplicated.
3. If the refresh token itself is expired or rejected (`401`), the session is
   cleared and you are asked to sign in again.

`RefreshView` lives in `authentication/views.py` and is routed at
`/auth/refresh/` in `authentication/urls.py`. It expects
`{ "refresh_token": "..." }` and returns
`{ "message": "Token refreshed", "access_token": "...", "refresh_token": "..." }`.
`ROTATE_REFRESH_TOKENS` is `False` in `SIMPLE_JWT`, so the same refresh token
is returned; the frontend already accepts a rotated one if you turn it on. If
you enable rotation with blacklisting, add
`rest_framework_simplejwt.token_blacklist` to `INSTALLED_APPS` (needs a
migration).

## Notes

- `StrictMode` is disabled on purpose: its double-mount in dev would open and
  immediately close the socket, spamming the room with join/leave notices.
- Message length is capped at 1000 characters, matching
  `ChatConsumer.MAX_MESSAGE_LENGTH`.
- A rejected socket handshake (invalid/expired token) shows as close code
  `1006` in the browser because the consumer calls `close()` before
  `accept()`; the UI treats a never-opened socket as a connection failure and
  offers Rejoin, which refreshes the token first.
