const BASE = import.meta.env.VITE_API_URL ?? ''
const TOKEN_KEY = 'zenith_token'

export type Profile = { nickname: string; age_range: string; city: string | null }
export type ChatMsg = { role: 'user' | 'assistant'; content: string; mood?: string | null; flag?: string | null }
export type ChatReply = { reply: string; mood: string | null; mood_confidence: number; crisis: boolean; suggest_help: boolean }
export type Helpline = { name: string; phone: string; alt_phone: string | null; hours: string; url: string }
export type Helplines = { crisis_lines: Helpline[]; emergency: { name: string; phone: string }; international: { name: string; url: string } }
export type Professional = {
  name: string; kind: string; address: string | null; phone: string | null; website: string | null
  opening_hours: string | null; lat: number; lon: number; distance_km: number; osm_url: string
}
export type ProfessionalsOut = { center: { lat: number; lon: number; place: string | null }; radius_km: number; results: Professional[]; attribution: string; note: string }
export type TopicSummary = { id: string; title: string; tagline: string }
export type Topic = TopicSummary & {
  summary: string; signs: string[]; early_signs: string[]; coping: string[]; get_help: string
  sources: { label: string; url: string }[]
}

export const token = {
  get: () => { try { return localStorage.getItem(TOKEN_KEY) } catch { return null } },
  set: (t: string) => { try { localStorage.setItem(TOKEN_KEY, t) } catch { /* private mode */ } },
  clear: () => { try { localStorage.removeItem(TOKEN_KEY) } catch { /* private mode */ } },
}

export class ApiError extends Error {
  status: number
  constructor(status: number, message: string) { super(message); this.status = status }
}

async function req<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers)
  if (init.body) headers.set('Content-Type', 'application/json')
  const t = token.get()
  if (t) headers.set('Authorization', `Bearer ${t}`)
  const r = await fetch(BASE + path, { ...init, headers })
  if (!r.ok) {
    let msg = 'Something went wrong. Please try again.'
    try { const j = await r.json(); if (typeof j.detail === 'string') msg = j.detail } catch { /* not JSON */ }
    throw new ApiError(r.status, msg)
  }
  return r.status === 204 ? (undefined as T) : r.json()
}

export const api = {
  start: (b: { nickname: string; age_range: string; city: string; consent: boolean }) =>
    req<{ token: string; profile: Profile }>('/api/session', { method: 'POST', body: JSON.stringify(b) }),
  me: () => req<Profile>('/api/me'),
  deleteMe: () => req<void>('/api/me', { method: 'DELETE' }),
  history: () => req<ChatMsg[]>('/api/chat'),
  send: (message: string) => req<ChatReply>('/api/chat', { method: 'POST', body: JSON.stringify({ message }) }),
  helplines: () => req<Helplines>('/api/helplines'),
  professionals: (p: { lat?: number; lon?: number; city?: string; radius_km: number }) => {
    const q = new URLSearchParams()
    Object.entries(p).forEach(([k, v]) => v !== undefined && v !== '' && q.set(k, String(v)))
    return req<ProfessionalsOut>(`/api/professionals?${q}`)
  },
  topics: () => req<TopicSummary[]>('/api/topics'),
  topic: (id: string) => req<Topic>(`/api/topics/${id}`),
}
