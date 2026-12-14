import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api, type Topic } from '../api'
import { Footer, useSession } from '../App'

export default function TopicPage() {
  const { id = '' } = useParams()
  const { profile } = useSession()
  const [t, setT] = useState<Topic | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    setT(null); setError('')
    api.topic(id).then(setT).catch(e => setError(e.message))
    window.scrollTo(0, 0)
  }, [id])

  return (
    <>
      <div className="wrap" style={{ paddingTop: 32 }}>
        <p className="small"><Link to="/learn">← All topics</Link></p>
        {error && <div className="error">{error}</div>}
        {t && (
          <>
            <h1>{t.title}</h1>
            <p className="lead">{t.summary}</p>
            <div className="cols">
              <section className="card">
                <h3>Common signs</h3>
                <ul>{t.signs.map(s => <li key={s}>{s}</li>)}</ul>
              </section>
              <section className="card">
                <h3>Early signs to notice</h3>
                <ul>{t.early_signs.map(s => <li key={s}>{s}</li>)}</ul>
              </section>
              <section className="card">
                <h3>Things that can help</h3>
                <ul>{t.coping.map(s => <li key={s}>{s}</li>)}</ul>
              </section>
            </div>
            <section className="disclaimer">
              <h3>When to get help</h3>
              <p style={{ margin: 0 }}>{t.get_help}</p>
              <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', marginTop: 14 }}>
                <Link className="btn" to="/help">Find professionals near me</Link>
                <Link className="btn ghost" to={profile ? '/chat' : '/start'}>Talk to Zen about it</Link>
              </div>
            </section>
            <p className="small muted" style={{ marginTop: 20 }}>
              Sources: {t.sources.map((s, i) => <span key={s.url}>{i > 0 && ' · '}<a href={s.url} target="_blank" rel="noopener">{s.label}</a></span>)}
            </p>
          </>
        )}
      </div>
      <Footer />
    </>
  )
}
