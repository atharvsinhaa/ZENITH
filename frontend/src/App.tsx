import { createContext, useContext, useEffect, useState } from 'react'
import { Link, NavLink, Navigate, Route, Routes } from 'react-router-dom'
import { api, token, type Profile } from './api'
import Chat from './pages/Chat'
import Help from './pages/Help'
import Home from './pages/Home'
import Learn from './pages/Learn'
import Start from './pages/Start'
import TopicPage from './pages/Topic'

type Session = { profile: Profile | null; setProfile: (p: Profile | null) => void; ready: boolean }
const SessionCtx = createContext<Session>({ profile: null, setProfile: () => {}, ready: false })
export const useSession = () => useContext(SessionCtx)

export function Logo() {
  return (
    <svg width="30" height="30" viewBox="0 0 64 64" aria-hidden="true">
      <path d="M10 48 32 14l22 34" fill="none" stroke="#9fd8c8" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" />
      <circle cx="32" cy="14" r="5" fill="#f4c97a" />
    </svg>
  )
}

export default function App() {
  const [profile, setProfile] = useState<Profile | null>(null)
  const [ready, setReady] = useState(false)

  useEffect(() => {
    if (!token.get()) { setReady(true); return }
    api.me().then(setProfile).catch(() => token.clear()).finally(() => setReady(true))
  }, [])

  return (
    <SessionCtx.Provider value={{ profile, setProfile, ready }}>
      <header className="top">
        <div className="wrap">
          <Link to="/" className="logo"><Logo /> ZENITH</Link>
          <nav className="nav" aria-label="Main">
            <NavLink to="/chat">Talk</NavLink>
            <NavLink to="/learn">Learn</NavLink>
            <NavLink to="/help">Find help</NavLink>
          </nav>
          <Link to="/help#urgent" className="btn urgent">Need help now?</Link>
        </div>
      </header>
      <main>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/start" element={<Start />} />
          <Route path="/chat" element={!ready ? null : profile ? <Chat /> : <Navigate to="/start" replace />} />
          <Route path="/help" element={<Help />} />
          <Route path="/learn" element={<Learn />} />
          <Route path="/learn/:id" element={<TopicPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </SessionCtx.Provider>
  )
}

export function Footer() {
  return (
    <footer>
      <div className="wrap">
        <p>ZENITH is a wellbeing companion, not a medical service, and it can't diagnose or treat any condition. If you are in danger, call 112. For free 24/7 mental health support in India, call Tele-MANAS on 14416.</p>
        <p>Map data © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>. Built by <a href="https://github.com/atharvsinhaa">Atharv Sinha</a>.</p>
      </div>
    </footer>
  )
}
