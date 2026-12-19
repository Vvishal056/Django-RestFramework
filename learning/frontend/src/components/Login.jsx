import { useState } from 'react'
import { login } from '../lib/api.js'

export default function Login({ onLogin, notice }) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    if (busy) return

    setError('')
    setBusy(true)
    try {
      const data = await login(username.trim(), password)
      onLogin(data, username.trim())
    } catch (err) {
      setError(err.message)
      setBusy(false)
    }
  }

  return (
    <div className="auth-screen">
      <div className="auth-card">
        <div className="brand">
          <span className="brand-mark">#</span>
          <span className="brand-name">Channels Chat</span>
        </div>

        <h1 className="auth-title">Welcome back</h1>
        <p className="auth-subtitle">Sign in to join your team&apos;s chat rooms.</p>

        {notice && <div className="banner banner-info">{notice}</div>}

        <form className="auth-form" onSubmit={handleSubmit} noValidate>
          <label className="field">
            <span className="field-label">Username</span>
            <input
              className="input"
              name="username"
              autoComplete="username"
              autoFocus
              placeholder="e.g. dr.smith"
              value={username}
              onChange={(event) => setUsername(event.target.value)}
              required
            />
          </label>

          <label className="field">
            <span className="field-label">Password</span>
            <input
              className="input"
              name="password"
              type="password"
              autoComplete="current-password"
              placeholder="••••••••"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              required
            />
          </label>

          {error && <div className="banner banner-error">{error}</div>}

          <button className="btn btn-primary btn-block" type="submit" disabled={busy || !username || !password}>
            {busy ? 'Signing in…' : 'Sign in'}
          </button>
        </form>

        <p className="auth-footnote">
          Tokens are issued by <code>/auth/login/</code>, renewed through <code>/auth/refresh/</code> when
          the access token expires, and passed to the WebSocket as <code>?token=…</code>.
        </p>
      </div>
    </div>
  )
}
