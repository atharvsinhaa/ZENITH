import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, type TopicSummary } from '../api'
import { Footer } from '../App'

export default function Learn() {
  const [topics, setTopics] = useState<TopicSummary[]>([])
  const [error, setError] = useState('')
  useEffect(() => { api.topics().then(setTopics).catch(e => setError(e.message)) }, [])

  return (
    <>
      <div className="wrap" style={{ paddingTop: 40 }}>
        <h1>Understand what you’re feeling</h1>
        <p className="lead muted">Short, plain-language guides to common mental health conditions: what they are, early signs, what helps, and when to talk to a professional.</p>
        {error && <div className="error">{error}</div>}
        <div className="grid" style={{ marginTop: 24 }}>
          {topics.map(t => (
            <Link key={t.id} to={`/learn/${t.id}`} className="card topic-card">
              <h3>{t.title}</h3>
              <p className="muted small" style={{ margin: 0 }}>{t.tagline}</p>
            </Link>
          ))}
        </div>
        <p className="small muted" style={{ marginTop: 24 }}>These guides are for information only and are not a diagnosis. Only a qualified professional can assess your mental health.</p>
      </div>
      <Footer />
    </>
  )
}
