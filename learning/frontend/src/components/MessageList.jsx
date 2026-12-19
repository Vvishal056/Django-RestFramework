import { formatTime, initials, userLabel } from '../lib/ui.js'

function MessageRow({ message }) {
  const time = <time className="bubble-time">{formatTime(message.time)}</time>

  if (message.kind === 'system') {
    return (
      <div className="event">
        <span className="event-pill">{message.text}</span>
        {time}
      </div>
    )
  }

  if (message.kind === 'error') {
    return (
      <div className="event">
        <span className="event-pill event-pill-error">{message.text}</span>
        {time}
      </div>
    )
  }

  const own = message.own
  return (
    <div className={`message ${own ? 'message-own' : ''}`}>
      {!own && <div className="avatar">{initials(userLabel(message.user))}</div>}
      <div className="message-body">
        <div className="message-meta">
          <span className="message-author">{own ? 'You' : userLabel(message.user)}</span>
          {message.user?.role && <span className="role-chip">{message.user.role}</span>}
          {time}
        </div>
        <div className="bubble">{message.text}</div>
      </div>
    </div>
  )
}

export default function MessageList({ messages, listRef }) {
  return (
    <div className="messages" ref={listRef} role="log" aria-live="polite">
      {messages.length === 0 && (
        <div className="messages-empty">
          <p>No messages yet.</p>
          <span>Say hello to everyone in this room.</span>
        </div>
      )}
      {messages.map((message) => (
        <MessageRow key={message.id} message={message} />
      ))}
    </div>
  )
}
