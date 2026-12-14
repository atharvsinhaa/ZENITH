import { useState, type FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { api, token } from '../api'
import { useSession } from '../App'

const AGES = ['13-17', '18-24', '25-34', '35-44', '45+']

export default function Start() {
  const { setProfile } = useSession()
  const nav = useNavigate()
  const [nickname, setNickname] = useState('')
  const [age, setAge] = useState('')
  const [city, setCity] = useState('')
  const [consent, setConsent] = useState(false)
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [busy, setBusy] = useState(false)

  async function submit(e: FormEvent) {
    e.preventDefault()
    const errs: Record<string, string> = {}
    if (!nickname.trim()) errs.nickname = 'Pick any nickname, it doesn’t have to be your real name'
    if (!age) errs.age = 'Choose your age range'
    if (!consent) errs.consent = 'Please confirm you’ve read this to continue'
    setErrors(errs)
    if (Object.keys(errs).length) return
    setBusy(true)
    try {
      const r = await api.start({ nickname: nickname.trim(), age_range: age, city: city.trim(), consent })
      token.set(r.token)
      setProfile(r.profile)
      nav('/chat')
    } catch (err) {
      setErrors({ form: (err as Error).message })
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="wrap">
      <form className="card narrow stack" onSubmit={submit} noValidate>
        <h1 style={{ fontSize: '2rem' }}>Start anonymously</h1>
        <p className="muted">We only ask for what helps Zen support you. No real name, email or phone number.</p>

        <div>
          <label htmlFor="nick">Nickname</label>
          <input id="nick" type="text" maxLength={40} placeholder="Sky" value={nickname}
            onChange={e => { setNickname(e.target.value); setErrors(x => ({ ...x, nickname: '' })) }} />
          {errors.nickname && <div className="error">{errors.nickname}</div>}
        </div>

        <div>
          <label htmlFor="age">Age range</label>
          <select id="age" value={age} onChange={e => { setAge(e.target.value); setErrors(x => ({ ...x, age: '' })) }}>
            <option value="">Choose…</option>
            {AGES.map(a => <option key={a} value={a}>{a}</option>)}
          </select>
          {errors.age && <div className="error">{errors.age}</div>}
        </div>

        <div>
          <label htmlFor="city">City <span className="muted small">(optional, helps find professionals near you)</span></label>
          <input id="city" type="text" maxLength={80} placeholder="Gurugram" value={city} onChange={e => setCity(e.target.value)} />
        </div>

        <label className="check">
          <input type="checkbox" checked={consent} onChange={e => { setConsent(e.target.checked); setErrors(x => ({ ...x, consent: '' })) }} />
          <span>I understand ZENITH is a supportive AI companion, not a doctor or therapist. In an emergency I’ll call 112 or Tele-MANAS on 14416. I can delete my data at any time.</span>
        </label>
        {errors.consent && <div className="error">{errors.consent}</div>}
        {errors.form && <div className="error">{errors.form}</div>}

        <button className="btn" type="submit" disabled={busy}>{busy ? 'Starting…' : 'Start talking'}</button>
      </form>
    </div>
  )
}
