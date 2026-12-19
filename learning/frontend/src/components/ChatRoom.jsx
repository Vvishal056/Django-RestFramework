import { useEffect, useMemo, useRef, useState } from 'react'
import { leaveRoom } from '../lib/api.js'
import { useChatSocket } from '../lib/useChatSocket.js'
import { initials } from '../lib/ui.js'
import MessageList from './MessageList.jsx'

const ROOM_PATTERN = /^[-a-zA-Z0-9_]+$/
const MAX_MESSAGE_LENGTH = 1000
const RECENT_KEY = 'chat:recentRooms'
const LAST_ROOM_KEY = 'chat:lastRoom'

function readRecentRooms() {
  try {
    const parsed = JSON.parse(localStorage.getItem(RECENT_KEY) || '[]')
    return Array.isArray(parsed) ? parsed.filter((room) => typeof room === 'string') : []
  } catch {
    return []
  }
}

const STATUS_LABEL = {
  idle: 'Not connected',
  connecting: 'Connecting…',
  open: 'Connected',
  closed: 'Disconnected',
}

function ChatView({ room, session, token, onExit }) {
  const { status, messages, closeInfo, sendMessage } = useChatSocket({
    room,
    token,
    me: session.username,
    onAuthError: () => onExit('expired'),
  })

  const [draft, setDraft] = useState('')
  const [leaving, setLeaving] = useState(false)
  const listRef = useRef(null)
  const textareaRef = useRef(null)

  useEffect(() => {
    const node = listRef.current
    if (node) node.scrollTop = node.scrollHeight
  }, [messages.length])

  useEffect(() => {
    const node = textareaRef.current
    if (!node) return
    node.style.height = 'auto'
    node.style.height = `${Math.min(node.scrollHeight, 160)}px`
  }, [draft])

  function handleSubmit(event) {
    event.preventDefault()
    const text = draft.trim()
    if (!text || status !== 'open') return
    if (sendMessage(text)) setDraft('')
  }

  function handleKeyDown(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault()
      handleSubmit(event)
    }
  }

  async function handleLeave() {
    if (leaving) return
    setLeaving(true)
    try {
      await leaveRoom(room, token)
    } catch {
      // The local socket is closed on unmount regardless; the server-side
      // leave is best effort here.
    } finally {
      onExit('left')
    }
  }

  const connection = useMemo(() => {
    if (status === 'closed' && closeInfo?.code === 4401) {
      return 'Your session is no longer valid.'
    }
    if (status === 'closed' && closeInfo?.code === 4000) {
      return 'You left this room.'
    }
    if (status === 'closed' && closeInfo && !closeInfo.wasOpen) {
      // The consumer closes before accept() when the JWT is missing/invalid,
      // which the browser surfaces as a failed handshake (code 1006).
      return 'Could not open the WebSocket. Check that the Django server is running and your session is still valid.'
    }
    if (status === 'closed') {
      return 'Connection lost. The server may be offline.'
    }
    if (status === 'connecting') return 'Opening WebSocket…'
    if (status === 'open') return 'Live — messages arrive in real time.'
    return ''
  }, [status, closeInfo])

  return (
    <section className="chat">
      <header className="chat-header">
        <div className="chat-heading">
          <h2>#{room}</h2>
          <span className={`status status-${status}`}>
            <span className="status-dot" />
            {STATUS_LABEL[status]}
          </span>
        </div>
        <button className="btn btn-ghost" type="button" onClick={handleLeave} disabled={leaving}>
          {leaving ? 'Leaving…' : 'Leave room'}
        </button>
      </header>

      {status === 'closed' && (
        <div className="banner banner-warn chat-banner">
          <span>{connection}</span>
          <div className="chat-banner-actions">
            <button className="btn btn-small" type="button" onClick={() => onExit('rejoin')}>
              Rejoin
            </button>
            <button className="btn btn-small btn-ghost" type="button" onClick={() => onExit('left')}>
              Back to rooms
            </button>
          </div>
        </div>
      )}

      <MessageList messages={messages} listRef={listRef} />

      <form className="composer" onSubmit={handleSubmit}>
        <textarea
          ref={textareaRef}
          className="composer-input"
          rows={1}
          maxLength={MAX_MESSAGE_LENGTH}
          placeholder={status === 'open' ? `Message #${room}` : 'Waiting for the connection…'}
          value={draft}
          disabled={status !== 'open'}
          onChange={(event) => setDraft(event.target.value)}
          onKeyDown={handleKeyDown}
        />
        <div className="composer-side">
          <span className="composer-count">
            {draft.length > MAX_MESSAGE_LENGTH - 100 ? `${draft.length}/${MAX_MESSAGE_LENGTH}` : ''}
          </span>
          <button className="btn btn-primary" type="submit" disabled={status !== 'open' || !draft.trim()}>
            Send
          </button>
        </div>
      </form>
      <p className="composer-hint">Enter to send · Shift + Enter for a new line</p>
    </section>
  )
}

export default function ChatRoom({ session, ensureFreshToken, onLogout }) {
  const [roomInput, setRoomInput] = useState(() => localStorage.getItem(LAST_ROOM_KEY) || 'general')
  const [activeRoom, setActiveRoom] = useState(null)
  const [activeToken, setActiveToken] = useState(null)
  const [attempt, setAttempt] = useState(0)
  const [notice, setNotice] = useState('')
  const [recentRooms, setRecentRooms] = useState(readRecentRooms)
  const [joining, setJoining] = useState(false)
  const authRetryRef = useRef(false)

  async function joinRoom(name) {
    if (joining) return

    const room = String(name).trim()
    if (!room) {
      setNotice('Enter a room name first.')
      return
    }
    if (!ROOM_PATTERN.test(room)) {
      setNotice('Room names may only contain letters, numbers, hyphens and underscores.')
      return
    }

    setJoining(true)
    let token = null
    try {
      // Refresh the access token first if it is (about to be) expired, so the
      // WebSocket handshake carries a valid JWT for JWTAuthMiddleware.
      token = await ensureFreshToken()
    } catch {
      token = null
    } finally {
      setJoining(false)
    }

    if (!token) {
      setNotice('Could not refresh your session. Check that the backend is reachable.')
      return
    }

    authRetryRef.current = false
    localStorage.setItem(LAST_ROOM_KEY, room)
    setRecentRooms((previous) => {
      const next = [room, ...previous.filter((item) => item !== room)].slice(0, 6)
      localStorage.setItem(RECENT_KEY, JSON.stringify(next))
      return next
    })
    setNotice('')
    setAttempt((value) => value + 1)
    setActiveToken(token)
    setActiveRoom(room)
  }

  async function handleExit(reason) {
    if (reason === 'expired') {
      // The socket was rejected while we thought the token was valid. Give the
      // refresh token one chance before forcing a logout.
      if (authRetryRef.current) {
        onLogout('expired')
        return
      }
      authRetryRef.current = true
      try {
        const token = await ensureFreshToken({ force: true })
        if (token) {
          setActiveToken(token)
          setAttempt((value) => value + 1)
          return
        }
        // A null result means the refresh token was rejected and App has
        // already logged out (this view unmounts).
      } catch {
        // Backend unreachable — keep the session and let the user retry.
        setNotice('Could not refresh your session. Check that the backend is reachable.')
      }
      return
    }

    if (reason === 'rejoin' && activeRoom) {
      let token = null
      try {
        token = await ensureFreshToken()
      } catch {
        token = null
      }
      if (token) {
        setActiveToken(token)
        setAttempt((value) => value + 1)
      } else {
        setNotice('Could not refresh your session. Check that the backend is reachable.')
      }
      return
    }

    if (reason === 'left' && activeRoom) {
      setNotice(`You left #${activeRoom}.`)
    }
    setActiveRoom(null)
    setActiveToken(null)
  }

  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-mark">#</span>
          <span className="brand-name">Channels Chat</span>
        </div>

        <div className="user-card">
          <div className="avatar avatar-lg">{initials(session.username)}</div>
          <div className="user-info">
            <span className="user-name">{session.username}</span>
            <span className="user-meta">Signed in</span>
          </div>
          <button className="btn btn-small btn-ghost" type="button" onClick={() => onLogout()}>
            Log out
          </button>
        </div>

        <form
          className="join-form"
          onSubmit={(event) => {
            event.preventDefault()
            joinRoom(roomInput)
          }}
        >
          <label className="field">
            <span className="field-label">Room name</span>
            <input
              className="input"
              placeholder="general"
              value={roomInput}
              onChange={(event) => setRoomInput(event.target.value)}
            />
          </label>
          <button className="btn btn-primary btn-block" type="submit" disabled={joining}>
            {joining ? 'Joining…' : activeRoom ? 'Switch room' : 'Join room'}
          </button>
        </form>

        {recentRooms.length > 0 && (
          <div className="recent">
            <span className="section-label">Recent</span>
            <div className="recent-list">
              {recentRooms.map((room) => (
                <button
                  key={room}
                  type="button"
                  className={`chip ${room === activeRoom ? 'chip-active' : ''}`}
                  onClick={() => {
                    setRoomInput(room)
                    joinRoom(room)
                  }}
                >
                  #{room}
                </button>
              ))}
            </div>
          </div>
        )}

        <div className="sidebar-note">
          <span className="section-label">Endpoint</span>
          <code>ws/chat/&lt;room&gt;/?token=…</code>
          <span className="sidebar-note-text">
            The JWT is read by <code>JWTAuthMiddleware</code>; leave requests go to{' '}
            <code>POST /chat/rooms/&lt;room&gt;/leave/</code>.
          </span>
        </div>
      </aside>

      <main className="main">
        {notice && <div className="banner banner-info main-banner">{notice}</div>}

        {activeRoom && activeToken ? (
          <ChatView
            key={`${activeRoom}:${attempt}`}
            room={activeRoom}
            session={session}
            token={activeToken}
            onExit={handleExit}
          />
        ) : (
          <div className="empty-state">
            <div className="empty-glyph">#</div>
            <h2>Pick a room to start chatting</h2>
            <p>
              Enter a room name on the left, or reuse one of your recent rooms. Anyone who joins the same
              room name lands in the same channel group.
            </p>
            <div className="empty-actions">
              {recentRooms.slice(0, 3).map((room) => (
                <button key={room} className="chip" type="button" onClick={() => joinRoom(room)}>
                  #{room}
                </button>
              ))}
            </div>
          </div>
        )}
      </main>
    </div>
  )
}
