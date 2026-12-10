import { useEffect, useState } from 'react'
import { History, Sparkles } from 'lucide-react'
import { getScreenReplay, scoreScreen } from '../services/api.js'

const FALLBACK_CITIES = ['Mumbai', 'Chennai', 'Jaipur', 'Bengaluru', 'Delhi', 'Ahmedabad', 'Kolkata', 'Hyderabad', 'Guwahati']

const BARS = [
  { key: 'rain_7_percentile', label: '7-day rain', weight: '60%' },
  { key: 'rain_30_percentile', label: '30-day rain', weight: '25%' },
  { key: 'rain_1_percentile', label: '1-day rain', weight: '15%' },
  { key: 'soil_root_percentile', label: 'Soil moisture', weight: 'modulates' },
]

function RiskChecker({ screen }) {
  const cities = (screen?.data?.items ?? []).map((item) => item.city)
  const cityOptions = cities.length ? cities : FALLBACK_CITIES
  const events = screen?.data?.reference?.documented_events ?? []

  const [city, setCity] = useState(cityOptions[0])
  const [values, setValues] = useState({ rainfall_1d: 24, rainfall_7d: 120 })
  const [result, setResult] = useState(null)
  const [state, setState] = useState('idle')
  const [replayDate, setReplayDate] = useState('')
  const [replay, setReplay] = useState(null)
  const [replayState, setReplayState] = useState('idle')

  useEffect(() => {
    if (!cityOptions.includes(city)) setCity(cityOptions[0])
  }, [cityOptions, city])

  const update = (key) => (event) => {
    setValues((current) => ({ ...current, [key]: event.target.value }))
  }

  const submit = async (event) => {
    event.preventDefault()
    setState('loading')
    try {
      const payload = {
        city,
        rainfall_1d: Number(values.rainfall_1d),
        rainfall_7d: Number(values.rainfall_7d),
      }
      setResult(await scoreScreen(payload))
      setState('success')
    } catch {
      setState('error')
    }
  }

  const loadReplay = async (event) => {
    const date = event.target.value
    setReplayDate(date)
    if (!date) {
      setReplay(null)
      return
    }
    setReplayState('loading')
    try {
      setReplay(await getScreenReplay(date))
      setReplayState('success')
    } catch {
      setReplayState('error')
    }
  }

  return (
    <section className="dashboard-section ig-panel" id="risk-checker" aria-labelledby="risk-checker-title">
      <div className="ig-section-head">
        <span className="ig-kicker">Rain goes in, number comes out</span>
        <h2 id="risk-checker-title" className="ig-headline ig-headline--sm">Type in some rain and see what the index says.</h2>
        <p className="ig-lede">Pick a city, add today&apos;s rain and the last seven days. Soil moisture comes from that city&apos;s live NASA POWER record, so the rain numbers are the only ones you are making up.</p>
      </div>
      <form className="risk-checker" onSubmit={submit}>
        <div className="risk-checker-fields">
          <label className="risk-checker-field">
            <span>City</span>
            <select value={city} onChange={(event) => setCity(event.target.value)}>
              {cityOptions.map((option) => (
                <option key={option} value={option}>{option}</option>
              ))}
            </select>
          </label>
          <label className="risk-checker-field">
            <span>Rain today <small>mm</small></span>
            <input type="number" inputMode="decimal" value={values.rainfall_1d} onChange={update('rainfall_1d')} step="0.1" min="0" max="2000" required />
          </label>
          <label className="risk-checker-field">
            <span>Rain, last 7 days <small>mm</small></span>
            <input type="number" inputMode="decimal" value={values.rainfall_7d} onChange={update('rainfall_7d')} step="0.1" min="0" max="6000" required />
          </label>
        </div>
        <button className="risk-checker-submit" type="submit" disabled={state === 'loading'}>
          {state === 'loading' ? 'Scoring…' : 'Score flood stress'}
        </button>
      </form>
      {state === 'error' && <p className="demo-note">The screen did not respond. Check the values and try again.</p>}
      {result && (
        <div className="risk-checker-result">
          <div className="risk-checker-score">
            <strong>{result.index.toFixed(2)}</strong>
            <span className={`risk-level-badge ${result.level.toLowerCase()}`}>{result.level}</span>
          </div>
          <div className="risk-checker-copy">
            <h3>Flood-stress index · {result.location}</h3>
            <div className="stress-bars">
              {BARS.map((bar) => (
                <div className="stress-bar" key={bar.key}>
                  <span>{bar.label} <small>{bar.weight}</small></span>
                  <span className="stress-bar-track">
                    <span className="stress-bar-fill" style={{ width: `${Math.round((result.components[bar.key] ?? 0) * 100)}%` }} />
                  </span>
                  <span className="stress-bar-value">{Math.round((result.components[bar.key] ?? 0) * 100)}th pct</span>
                </div>
              ))}
            </div>
            <p>{result.soil_basis}. Rain is scored against {result.location}&apos;s own 2000-2023 record: median rain scores zero stress, the wettest day on record scores one.</p>
          </div>
        </div>
      )}

      <div className="replay-block">
        <div className="ig-section-head ig-section-head--sub replay-heading">
          <div className="ig-head-row">
            <span className="ig-kicker">One day that actually flooded</span>
            <span className="integration-tag"><History size={13} aria-hidden="true" /> INDIA FLOOD INVENTORY</span>
          </div>
          <h3 className="ig-subhead">Replay a day when it actually flooded.</h3>
        </div>
        <span className="aside-note aside-note--dark">
          pick 2 december 2015. chennai scores 0.99 that day. every other city stays low, which is the whole project in one screenshot.
        </span>
        <label className="risk-checker-field replay-select">
          <span>Documented event day</span>
          <select value={replayDate} onChange={loadReplay}>
            <option value="">Pick a documented flood day…</option>
            {events.map((event) => (
              <option key={`${event.city}-${event.date}`} value={event.date}>
                {event.city} · {event.date} (index {event.index.toFixed(2)})
              </option>
            ))}
          </select>
        </label>
        {replayState === 'error' && <p className="demo-note">That date is outside the bundled 2000-2023 record.</p>}
        {replay && (
          <ul className="replay-list">
            {replay.items.map((item) => (
              <li key={item.city}>
                <span>{item.location.split(',')[0]}</span>
                <span className={`replay-index level-${item.level.toLowerCase()}`}>{item.index.toFixed(2)}</span>
                <span className="replay-tag">{item.documented_event_day ? 'documented flood day' : 'no event on record'}</span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </section>
  )
}

export default RiskChecker
