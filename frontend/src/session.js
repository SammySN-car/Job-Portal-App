const KEYS = ['token', 'role', 'id', 'file_name']

export function session() {
  return { token: localStorage.getItem('token'), role: localStorage.getItem('role'), id: localStorage.getItem('id') }
}
export function saveSession({ token, role, id }) {
  localStorage.setItem('token', token)
  localStorage.setItem('role', role)
  localStorage.setItem('id', id)
}
export function clearSession() {
  KEYS.forEach((k) => localStorage.removeItem(k))
}
export function homeFor(role) {
  return role === 'recruiter' ? '/admin' : '/dashboard'
}

/** "Python, SQL ,vue" -> ['python', 'sql', 'vue'] for comparing; keeps display casing separately. */
export function skillList(text) {
  return String(text || '').split(/[,;\n]/).map((s) => s.trim()).filter(Boolean)
}
export function matchSkills(required, have) {
  const mine = new Set(skillList(have).map((s) => s.toLowerCase()))
  const need = skillList(required)
  const hits = need.filter((s) => mine.has(s.toLowerCase()))
  return { need, hits, mine }
}

export function salary(min, max) {
  const k = (v) => (v >= 1000 ? `${Math.round(v / 1000)}k` : `${v}`)
  if (min && max) return `$${k(min)}–$${k(max)}`
  if (min) return `from $${k(min)}`
  if (max) return `up to $${k(max)}`
  return 'Salary not listed'
}
export function niceDate(value) {
  if (!value) return '—'
  const d = new Date(value.length > 10 ? value.replace(' ', 'T') : `${value}T00:00:00`)
  return Number.isNaN(d.getTime()) ? value : d.toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' })
}
export function daysLeft(deadline) {
  const d = new Date(`${deadline}T00:00:00`)
  const t = new Date()
  t.setHours(0, 0, 0, 0)
  return Math.round((d - t) / 86400000)
}
export const STATUS_LABEL = { pending: 'In review', shortlisted: 'Shortlisted', rejected: 'Not selected' }
