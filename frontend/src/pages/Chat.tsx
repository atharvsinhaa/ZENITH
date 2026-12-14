import { useEffect, useRef, useState, type FormEvent, type KeyboardEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api, token, type ChatMsg } from '../api'
import { useSession } from '../App'

const STARTERS = ['I’ve been feeling anxious lately', 'I can’t sleep properly', 'I feel lonely', 'Exams are stressing me out']

type Item = ChatMsg & { suggest?: boolean }

export default function Chat() {
  const { profile, setProfile } = useSession()
  const nav = useNavigate()
  const [items, setItems] = useState<Item[]>([])
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [confirmDelete, setConfirmDelete] = useState(false)
  const end = useRef<HTMLDivElement>(null)

  useEffect(() => { api.history().then(setItems).catch(() => {}) }, [])
  useEffect(() => { end.current?.scrollIntoView({ behavior: 'smooth' }) }, [items, busy])

  async function send(message: string) {
    const m = message.trim()
    if (!m || busy) return
    setError('')
    setText('')
    setItems(xs => [...xs, { role: 'user', content: m }])
    setBusy(true)
    try {
      const r = await api.send(m)
      setItems(xs => [...xs, { role: 'assistant', content: r.reply, flag: r.crisis ? 'crisis' : null, suggest: r.suggest_help && !r.crisis }])
    } catch (e) {
      setError((e as Error).message)
      setItems(xs => xs.slice(0, -1))
      setText(m)
    } finally {
      setBusy(false)
    }
  }

  function onSubmit(e: FormEvent) { e.preventDefault(); send(text) }
  function onKey(e: KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(text) }
  }

  async function deleteAll() {
    try { await api.deleteMe() } catch { /* already gone */ }
    token.clear()
    setProfile(null)
    nav('/')
  }

  return (
    <div className="chat">
      <div className="chat-head">
        <div className="grow">
          <strong>Zen</strong> <span className="muted small">· your supportive companion</span>
        </div>
        {confirmDelete ? (
          <>
            <span className="small">Delete your profile and every message?</span>
            <button className="btn urgent" onClick={deleteAll}>Delete</button>
            <button className="linkbtn" onClick={() => setConfirmDelete(false)}>Cancel</button>
          </>
        ) : (
          <button className="linkbtn" onClick={() => setConfirmDelete(true)}>Delete my data</button>
        )}
      </div>

      <div className="msgs" aria-live="polite">
        {items.length === 0 && (
          <div className="stack">
            <div className="bubble assistant">Hi {profile?.nickname}, I’m Zen. This is a safe space to share whatever’s on your mind. How are you feeling today?</div>
            <div className="starter">
              {STARTERS.map(s => <button key={s} className="chip" onClick={() => send(s)}>{s}</button>)}
            </div>
          </div>
        )}
        {items.map((m, i) => (
          <div key={i} style={{ display: 'contents' }}>
            <div className={`bubble ${m.role} ${m.flag === 'crisis' ? 'crisis' : ''}`}>{m.content}</div>
            {m.flag === 'crisis' && m.role === 'assistant' && (
              <div className="nudge" style={{ background: 'var(--alert-soft)' }}>
                <p><strong>Talk to someone now:</strong> Tele-MANAS is free and open 24/7.</p>
                <a className="btn urgent" href="tel:14416">Call 14416</a>
              </div>
            )}
            {m.suggest && (
              <div className="nudge">
                <p>It might help to talk to a professional. You can see psychologists and psychiatrists near you.</p>
                <Link className="btn" to="/help">Find help near me</Link>
              </div>
            )}
          </div>
        ))}
        {busy && <div className="typing">Zen is typing…</div>}
        <div ref={end} />
      </div>

      <form className="composer" onSubmit={onSubmit}>
        <label htmlFor="msg" className="sr-only" style={{ position: 'absolute', left: -9999 }}>Message</label>
        <textarea id="msg" rows={1} maxLength={2000} placeholder="Type how you’re feeling…" value={text}
          onChange={e => setText(e.target.value)} onKeyDown={onKey} />
        <button className="btn" type="submit" disabled={busy || !text.trim()}>Send</button>
      </form>
      {error && <div className="error" style={{ padding: '0 20px 12px' }}>{error}</div>}
    </div>
  )
}
