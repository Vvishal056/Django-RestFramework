import { useCallback, useEffect, useRef, useState } from 'react'
import { roomSocketUrl } from './api.js'
import { userLabel } from './ui.js'

let sequence = 0
const nextId = () => `m${++sequence}`

/**
 * Opens one WebSocket to `ws/chat/<room>/?token=…` and mirrors the consumer's
 * protocol into a list of renderable entries.
 *
 * Consumer → client types handled:
 *   chat.joined, chat.user_joined, chat.user_left, chat.message,
 *   chat.left, chat.error
 *
 * Client → consumer: `{ "message": "..." }`
 */
export function useChatSocket({ room, token, me, onAuthError }) {
  const [status, setStatus] = useState('idle') // idle | connecting | open | closed
  const [messages, setMessages] = useState([])
  const [closeInfo, setCloseInfo] = useState(null)
  const socketRef = useRef(null)

  // Keep the latest callback without re-running the socket effect.
  const authErrorRef = useRef(onAuthError)
  authErrorRef.current = onAuthError

  useEffect(() => {
    if (!room || !token) {
      setStatus('idle')
      return undefined
    }

    setMessages([])
    setCloseInfo(null)
    setStatus('connecting')

    const socket = new WebSocket(roomSocketUrl(room, token))
    socketRef.current = socket
    let opened = false

    const append = (entry) => {
      setMessages((previous) => [...previous, { id: nextId(), time: new Date().toISOString(), ...entry }])
    }

    socket.onopen = () => {
      opened = true
      setStatus('open')
    }

    socket.onmessage = (event) => {
      let data
      try {
        data = JSON.parse(event.data)
      } catch {
        return
      }

      switch (data.type) {
        case 'chat.joined':
          append({ kind: 'system', text: `You joined #${data.room}` })
          break
        case 'chat.user_joined':
          append({ kind: 'system', text: `${userLabel(data.user)} joined the room` })
          break
        case 'chat.user_left':
          append({ kind: 'system', text: `${userLabel(data.user)} left the room` })
          break
        case 'chat.message':
          append({
            kind: 'message',
            text: data.message,
            user: data.user,
            own: data.user?.username === me,
          })
          break
        case 'chat.left':
          append({ kind: 'system', text: 'You left the room' })
          break
        case 'chat.error':
          append({ kind: 'error', text: data.message || 'Something went wrong.' })
          break
        default:
          break
      }
    }

    socket.onerror = () => {
      // A close event always follows; handled below.
    }

    socket.onclose = (event) => {
      socketRef.current = null
      setStatus('closed')
      setCloseInfo({ code: event.code, reason: event.reason, wasOpen: opened })
      if (event.code === 4401) {
        authErrorRef.current?.()
      }
    }

    return () => {
      socket.onopen = null
      socket.onmessage = null
      socket.onerror = null
      socket.onclose = null
      try {
        if (socket.readyState === WebSocket.OPEN || socket.readyState === WebSocket.CONNECTING) {
          socket.close(1000, 'view closed')
        }
      } catch {
        // ignore
      }
      socketRef.current = null
    }
  }, [room, token, me])

  const sendMessage = useCallback((text) => {
    const socket = socketRef.current
    if (!socket || socket.readyState !== WebSocket.OPEN) return false
    socket.send(JSON.stringify({ message: text }))
    return true
  }, [])

  return { status, messages, closeInfo, sendMessage }
}
