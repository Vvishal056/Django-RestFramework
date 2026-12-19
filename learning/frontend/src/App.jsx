import { useCallback, useEffect, useRef, useState } from 'react'
import Login from './components/Login.jsx'
import ChatRoom from './components/ChatRoom.jsx'
import { isTokenExpired, refreshAccessToken } from './lib/api.js'

const STORAGE_KEY = 'chat:session'

function readStoredSession() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return null
    const parsed = JSON.parse(raw)
    if (!parsed?.accessToken || !parsed?.refreshToken || !parsed?.username) {
      localStorage.removeItem(STORAGE_KEY)
      return null
    }
    return parsed
  } catch {
    return null
  }
}

function persistSession(session) {
  if (session) localStorage.setItem(STORAGE_KEY, JSON.stringify(session))
  else localStorage.removeItem(STORAGE_KEY)
}

export default function App() {
  const [ready, setReady] = useState(false)
  const [session, setSession] = useState(null)
  const [notice, setNotice] = useState('')

  // Mirror of the session for async code (token refresh, socket callbacks)
  // that must read the latest tokens without waiting for a re-render.
  const sessionRef = useRef(null)
  const refreshInFlight = useRef(null)

  const handleLogout = useCallback((reason) => {
    sessionRef.current = null
    persistSession(null)
    setSession(null)
    setNotice(reason === 'expired' ? 'Your session expired. Please sign in again.' : '')
  }, [])

  const handleLogin = useCallback((data, username) => {
    const next = {
      username,
      accessToken: data.access_token,
      refreshToken: data.refresh_token,
    }
    sessionRef.current = next
    persistSession(next)
    setNotice('')
    setSession(next)
  }, [])

  /**
   * Return a currently valid access token, refreshing it with the refresh
   * token when it is (about to be) expired. Resolves null when the caller
   * must sign in again (or the backend is unreachable).
   */
  const ensureFreshToken = useCallback(
    async ({ force = false } = {}) => {
      const current = sessionRef.current
      if (!current) return null
      if (!force && !isTokenExpired(current.accessToken, 20_000)) return current.accessToken

      if (isTokenExpired(current.refreshToken)) {
        handleLogout('expired')
        return null
      }

      if (!refreshInFlight.current) {
        refreshInFlight.current = refreshAccessToken(current.refreshToken)
          .then((data) => {
            const latest = sessionRef.current
            if (!latest) return null
            const next = {
              ...latest,
              accessToken: data.access_token,
              refreshToken: data.refresh_token || latest.refreshToken,
            }
            sessionRef.current = next
            persistSession(next)
            setSession(next)
            return next.accessToken
          })
          .catch((error) => {
            if (error.status === 400 || error.status === 401) {
              handleLogout('expired')
              return null
            }
            throw error
          })
          .finally(() => {
            refreshInFlight.current = null
          })
      }

      // Auth failures resolve to null (and log out); network failures reject
      // so callers can keep the session and retry.
      return refreshInFlight.current
    },
    [handleLogout]
  )

  // Restore the stored session on load. If the access token has expired but
  // the refresh token is still good, silently refresh before showing the chat.
  useEffect(() => {
    let cancelled = false

    async function boot() {
      const stored = readStoredSession()
      if (!stored) {
        if (!cancelled) setReady(true)
        return
      }

      if (!isTokenExpired(stored.accessToken, 20_000)) {
        if (!cancelled) {
          sessionRef.current = stored
          setSession(stored)
          setReady(true)
        }
        return
      }

      if (isTokenExpired(stored.refreshToken)) {
        persistSession(null)
        if (!cancelled) {
          setNotice('Your session expired. Please sign in again.')
          setReady(true)
        }
        return
      }

      try {
        const data = await refreshAccessToken(stored.refreshToken)
        if (cancelled) return
        const next = {
          ...stored,
          accessToken: data.access_token,
          refreshToken: data.refresh_token || stored.refreshToken,
        }
        sessionRef.current = next
        persistSession(next)
        setSession(next)
      } catch (error) {
        if (cancelled) return
        if (error.status === 400 || error.status === 401) {
          persistSession(null)
          setNotice('Your session expired. Please sign in again.')
        } else {
          // Backend unreachable: keep the stored session so a reload retries.
          setNotice('Could not reach the backend to restore your session.')
        }
      } finally {
        if (!cancelled) setReady(true)
      }
    }

    boot()
    return () => {
      cancelled = true
    }
  }, [])

  if (!ready) {
    return (
      <div className="splash">
        <div className="splash-card">
          <span className="brand-mark">#</span>
          <span>Restoring your session…</span>
        </div>
      </div>
    )
  }

  return (
    <div className="app">
      {session ? (
        <ChatRoom
          session={session}
          ensureFreshToken={ensureFreshToken}
          onLogout={handleLogout}
        />
      ) : (
        <Login onLogin={handleLogin} notice={notice} />
      )}
    </div>
  )
}
