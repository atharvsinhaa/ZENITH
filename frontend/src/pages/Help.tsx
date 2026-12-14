import L from 'leaflet'
import { useEffect, useRef, useState, type FormEvent } from 'react'
import { api, type Helplines, type ProfessionalsOut } from '../api'
import { Footer, useSession } from '../App'

const pin = (color: string) => L.divIcon({
  className: '',
  html: `<svg width="26" height="36" viewBox="0 0 26 36"><path d="M13 35s12-12.6 12-22A12 12 0 0 0 1 13c0 9.4 12 22 12 22Z" fill="${color}" stroke="#fff" stroke-width="2"/><circle cx="13" cy="13" r="4.5" fill="#fff"/></svg>`,
  iconSize: [26, 36], iconAnchor: [13, 35], popupAnchor: [0, -30],
})

export default function Help() {
  const { profile } = useSession()
  const [lines, setLines] = useState<Helplines | null>(null)
  const [city, setCity] = useState(profile?.city ?? '')
  const [radius, setRadius] = useState(10)
  const [data, setData] = useState<ProfessionalsOut | null>(null)
  const [sel, setSel] = useState<number | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const mapEl = useRef<HTMLDivElement>(null)
  const map = useRef<L.Map | null>(null)
  const layer = useRef<L.LayerGroup | null>(null)
  const markers = useRef<L.Marker[]>([])

  useEffect(() => { api.helplines().then(setLines).catch(() => {}) }, [])
  useEffect(() => {
    if (location.hash === '#urgent') document.getElementById('urgent')?.scrollIntoView()
  }, [])

  useEffect(() => {
    if (!mapEl.current || map.current) return
    map.current = L.map(mapEl.current).setView([22.5, 79], 4)
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19, attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    }).addTo(map.current)
    layer.current = L.layerGroup().addTo(map.current)
    return () => { map.current?.remove(); map.current = null }
  }, [])

  useEffect(() => {
    if (!data || !map.current || !layer.current) return
    layer.current.clearLayers()
    const { lat, lon } = data.center
    L.marker([lat, lon], { icon: pin('#f4a300') }).bindPopup('You are here').addTo(layer.current)
    markers.current = data.results.map(p =>
      L.marker([p.lat, p.lon], { icon: pin('#1f3b5c') })
        .bindPopup(`<strong>${escapeHtml(p.name)}</strong><br>${escapeHtml(p.kind)} · ${p.distance_km} km`)
        .addTo(layer.current!),
    )
    const pts = [[lat, lon], ...data.results.map(p => [p.lat, p.lon])] as L.LatLngExpression[]
    map.current.fitBounds(L.latLngBounds(pts), { padding: [30, 30], maxZoom: 14 })
  }, [data])

  useEffect(() => {
    if (sel === null || !map.current || !data) return
    const p = data.results[sel]
    map.current.setView([p.lat, p.lon], 15)
    markers.current[sel]?.openPopup()
  }, [sel, data])

  async function search(params: { lat?: number; lon?: number; city?: string }) {
    setBusy(true); setError(''); setSel(null)
    try { setData(await api.professionals({ ...params, radius_km: radius })) }
    catch (e) { setError((e as Error).message) }
    finally { setBusy(false) }
  }

  function useLocation() {
    if (!navigator.geolocation) { setError('Your browser can’t share location. Enter a city instead.'); return }
    setBusy(true)
    navigator.geolocation.getCurrentPosition(
      pos => search({ lat: pos.coords.latitude, lon: pos.coords.longitude }),
      () => { setBusy(false); setError('Location permission was declined. Enter a city instead.') },
      { timeout: 10000 },
    )
  }

  function onCity(e: FormEvent) {
    e.preventDefault()
    if (!city.trim()) { setError('Enter a city, or use your location'); return }
    search({ city: city.trim() })
  }

  return (
    <>
      <div className="wrap" style={{ paddingTop: 32 }}>
        <section id="urgent" className="urgent-box">
          <h2>Need to talk to someone right now?</h2>
          <p>These helplines are free and confidential. If you’re in immediate danger, call <a href="tel:112"><strong>112</strong></a>.</p>
          <div className="lines">
            {(lines?.crisis_lines ?? []).map(h => (
              <div className="line" key={h.name}>
                <div className="small muted">{h.name}</div>
                <a className="num" href={`tel:${h.phone.replace(/\s/g, '')}`}>{h.phone}</a>
                <div className="small">{h.hours}</div>
              </div>
            ))}
          </div>
          {lines && <p className="small" style={{ marginTop: 12 }}>Outside India? <a href={lines.international.url}>Find a helpline in your country</a>.</p>}
        </section>

        <section style={{ marginTop: 40 }}>
          <h2>Find mental health professionals near you</h2>
          <p className="muted">Psychologists, psychiatrists, psychotherapists and counselling centres, from OpenStreetMap.</p>
          <form className="searchbar" onSubmit={onCity}>
            <div>
              <label htmlFor="city">City or area</label>
              <input id="city" type="text" placeholder="Gurugram" value={city} onChange={e => setCity(e.target.value)} />
            </div>
            <div style={{ flex: '0 1 140px' }}>
              <label htmlFor="radius">Within</label>
              <select id="radius" value={radius} onChange={e => setRadius(Number(e.target.value))}>
                {[5, 10, 20, 50].map(r => <option key={r} value={r}>{r} km</option>)}
              </select>
            </div>
            <button className="btn" type="submit" disabled={busy}>{busy ? 'Searching…' : 'Search'}</button>
            <button className="btn ghost" type="button" onClick={useLocation} disabled={busy}>Use my location</button>
          </form>
          {error && <div className="error">{error}</div>}

          <div className="split">
            <div id="map" ref={mapEl} />
            <div className="results">
              {!data && <div className="card muted">Search a city or share your location to see professionals near you.</div>}
              {data && data.results.length === 0 && (
                <div className="card">
                  <strong>No listings found within {data.radius_km} km.</strong>
                  <p className="muted small" style={{ marginTop: 6 }}>Try a larger distance, or call Tele-MANAS on 14416: they can refer you to services near you.</p>
                </div>
              )}
              {data?.results.map((p, i) => (
                <button key={p.osm_url} className={`card pro ${sel === i ? 'sel' : ''}`} onClick={() => setSel(i)}>
                  <span className="tag">{p.kind}</span> <span className="small muted">{p.distance_km} km away</span>
                  <h3 style={{ margin: '8px 0 4px' }}>{p.name}</h3>
                  {p.address && <div className="small muted">{p.address}</div>}
                  <div className="small" style={{ marginTop: 6, display: 'flex', gap: 14, flexWrap: 'wrap' }}>
                    {p.phone && <a href={`tel:${p.phone.split(/[;,]/)[0].replace(/\s/g, '')}`} onClick={e => e.stopPropagation()}>{p.phone.split(/[;,]/)[0]}</a>}
                    {p.website && <a href={p.website} target="_blank" rel="noopener" onClick={e => e.stopPropagation()}>Website</a>}
                    <a href={`https://www.openstreetmap.org/directions?to=${p.lat},${p.lon}`} target="_blank" rel="noopener" onClick={e => e.stopPropagation()}>Directions</a>
                  </div>
                </button>
              ))}
              {data && data.results.length > 0 && <p className="small muted">{data.note}</p>}
            </div>
          </div>
        </section>
      </div>
      <Footer />
    </>
  )
}

function escapeHtml(s: string) {
  return s.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]!))
}
