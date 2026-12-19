const API_BASE = (import.meta.env.VITE_API_BASE || '').replace(/\/+$/, '')

function apiError(message, status = 0) {
  const error = new Error(message)
  error.status = status
  return error
}

async function readBody(response) {
  const text = await response.text()
  if (!text) return null
  try {
    return JSON.parse(text)
  } catch {
    return text
  }
}

/** Pull a human readable message out of a DRF error payload. */
function errorMessage(payload, fallback) {
  if (!payload) return fallback
  if (typeof payload === 'string') return payload
  if (typeof payload.message === 'string') return payload.message
  if (typeof payload.detail === 'string') return payload.detail
  const [firstKey] = Object.keys(payload)
  if (firstKey) {
    const value = payload[firstKey]
    const text = Array.isArray(value) ? value.join(' ') : String(value)
    return `${firstKey}: ${text}`
  }
  return fallback
}

async function postJson(path, payload, fallbackMessage) {
  let response
  try {
    response = await fetch(`${API_BASE}${path}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
  } catch {
    throw apiError('Could not reach the backend. Is the Django server running on :8000?', 0)
  }
  const body = await readBody(response)
  return { response, body, fallbackMessage }
}

/** POST /auth/login/ — returns { access_token, refresh_token, message }. */
export async function login(username, password) {
  const { response, body } = await postJson('/auth/login/', { username, password })
  if (!response.ok || !body?.access_token) {
    throw apiError(errorMessage(body, 'Invalid username or password.'), response.status)
  }
  return body
}

/** POST /auth/refresh/ — exchanges a refresh token for a new access token. */
export async function refreshAccessToken(refreshToken) {
  const { response, body } = await postJson('/auth/refresh/', { refresh_token: refreshToken })
  if (!response.ok || !body?.access_token) {
    throw apiError(errorMessage(body, 'Your session has expired. Please sign in again.'), response.status)
  }
  return body
}

/** POST /chat/rooms/<room>/leave/ — asks the consumer to leave + close the socket. */
export async function leaveRoom(room, accessToken) {
  let response
  try {
    response = await fetch(`${API_BASE}/chat/rooms/${encodeURIComponent(room)}/leave/`, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${accessToken}`,
        'Content-Type': 'application/json',
      },
    })
  } catch {
    throw apiError('Could not reach the backend.', 0)
  }
  const body = await readBody(response)
  if (!response.ok) {
    throw apiError(errorMessage(body, 'Could not leave the room.'), response.status)
  }
  return body
}

/** Decode a JWT payload without verifying it (only used for UI/expiry checks). */
export function decodeToken(token) {
  try {
    const payload = token.split('.')[1]
    if (!payload) return null
    const normalized = payload.replace(/-/g, '+').replace(/_/g, '/')
    const padded = normalized.padEnd(normalized.length + ((4 - (normalized.length % 4)) % 4), '=')
    return JSON.parse(atob(padded))
  } catch {
    return null
  }
}

/**
 * True when the token is missing, malformed, or expires within `skewMs`.
 * Treating a malformed token as expired lets the caller attempt a refresh.
 */
export function isTokenExpired(token, skewMs = 5000) {
  const payload = decodeToken(token)
  if (!payload?.exp) return true
  return payload.exp * 1000 <= Date.now() + skewMs
}

/** Absolute WebSocket URL for a room, including the JWT for the middleware. */
export function roomSocketUrl(room, token) {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  const base = (import.meta.env.VITE_WS_BASE || `${protocol}//${window.location.host}`).replace(/\/+$/, '')
  return `${base}/ws/chat/${encodeURIComponent(room)}/?token=${encodeURIComponent(token)}`
}
