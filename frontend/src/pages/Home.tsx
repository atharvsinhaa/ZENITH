import { Link } from 'react-router-dom'
import { Footer, useSession } from '../App'

function Peak() {
  return (
    <svg className="peak" viewBox="0 0 420 300" role="img" aria-label="A path winding up to a mountain peak at sunrise">
      <circle cx="300" cy="86" r="46" fill="#f4c97a" opacity=".9" />
      <path d="M0 300 140 110l60 70 70-120 150 240Z" fill="#9fd8c8" opacity=".35" />
      <path d="M0 300 170 140l55 55 80-95 115 200Z" fill="#9fd8c8" opacity=".65" />
      <path d="M60 300c40-30 90-28 120-60s20-60 60-80 50-30 64-60" fill="none" stroke="#fff" strokeWidth="4" strokeDasharray="2 12" strokeLinecap="round" />
      <circle cx="304" cy="100" r="7" fill="#fff" />
    </svg>
  )
}

const FEATURES = [
  { icon: 'M4 6h16v10H8l-4 4Z', title: 'Talk it out, anonymously', text: 'Share what you’re feeling with Zen, a supportive AI companion. No name, email or phone number needed.' },
  { icon: 'M12 21s7-6.2 7-11a7 7 0 0 0-14 0c0 4.8 7 11 7 11Zm0-8a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z', title: 'Find professionals near you', text: 'When you need more than a chat, see psychologists, psychiatrists and counselling centres around you on a map.' },
  { icon: 'M4 5h7v14H4Zm9 0h7v14h-7Z', title: 'Understand what you feel', text: 'Plain-language guides on anxiety, depression, OCD, ADHD and more: early signs, what helps and when to get help.' },
]

export default function Home() {
  const { profile } = useSession()
  return (
    <>
      <section className="hero">
        <div className="wrap hero-grid">
          <div>
            <h1>A safe place to say how you really feel</h1>
            <p>ZENITH listens without judging, helps you make sense of your feelings, and points you to real help when you need it.</p>
            <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', marginTop: 24 }}>
              <Link className="btn" to={profile ? '/chat' : '/start'}>{profile ? `Continue as ${profile.nickname}` : 'Start anonymously'}</Link>
              <Link className="btn ghost" to="/learn">Learn about mental health</Link>
            </div>
          </div>
          <Peak />
        </div>
      </section>
      <div className="wrap">
        <div className="grid features">
          {FEATURES.map(f => (
            <div className="card feature" key={f.title}>
              <div className="icon"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinejoin="round" aria-hidden="true"><path d={f.icon} /></svg></div>
              <h3>{f.title}</h3>
              <p className="muted">{f.text}</p>
            </div>
          ))}
        </div>
        <div className="disclaimer">
          <strong>ZENITH supports you; it doesn’t replace professional care.</strong> If you’re thinking about harming yourself, please call Tele-MANAS on <a href="tel:14416">14416</a> (free, 24/7) or 112 in an emergency.
        </div>
      </div>
      <Footer />
    </>
  )
}
