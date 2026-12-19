export function initials(name = '') {
  const parts = String(name).trim().split(/[\s._-]+/).filter(Boolean)
  if (parts.length === 0) return '?'
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase()
  return (parts[0][0] + parts[1][0]).toUpperCase()
}

export function formatTime(iso) {
  const date = iso ? new Date(iso) : new Date()
  return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
}

export function userLabel(user) {
  return user?.username || 'Someone'
}
