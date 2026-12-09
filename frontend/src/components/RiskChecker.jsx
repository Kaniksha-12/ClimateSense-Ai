import { useState } from 'react'
import { Sparkles } from 'lucide-react'
import { scoreConditions } from '../services/api.js'

const FIELDS = [
  { key: 'rainfall', label: 'Rainfall', unit: 'mm', step: '0.1', min: 0, max: 2000 },
  { key: 'temperature', label: 'Temperature', unit: '°C', step: '0.1', min: -50, max: 60 },
  { key: 'humidity', label: 'Humidity', unit: '%', step: '1', min: 0, max: 100 },
  { key: 'pressure', label: 'Pressure', unit: 'kPa', step: '0.1', min: 50, max: 110 },
  { key: 'wind_speed', label: 'Wind speed', unit: 'm/s', step: '0.1', min: 0, max: 120 },
]

const DEFAULTS = {
  rainfall: 12.4,
  temperature: 28.5,
  humidity: 72,
  pressure: 100.2,
  wind_speed: 2.1,
}

function RiskChecker() {
  const [values, setValues] = useState(DEFAULTS)
  const [result, setResult] = useState(null)
  const [state, setState] = useState('idle')

  const update = (key) => (event) => {
    setValues((current) => ({ ...current, [key]: event.target.value }))
  }

  const submit = async (event) => {
    event.preventDefault()
    setState('loading')
    try {
      const payload = Object.fromEntries(
        FIELDS.map((field) => [field.key, Number(values[field.key])]),
      )
      setResult(await scoreConditions(payload))
      setState('success')
    } catch {
      setState('error')
    }
  }

  return (
    <section className="dashboard-section" id="risk-checker" aria-labelledby="risk-checker-title">
      <div className="section-heading">
        <div>
          <span className="section-kicker">RUN THE MODEL</span>
          <h2 id="risk-checker-title">Check flood risk for any conditions</h2>
        </div>
        <span className="integration-tag"><Sparkles size={13} aria-hidden="true" /> MODEL INPUT</span>
      </div>
      <form className="risk-checker" onSubmit={submit}>
        <div className="risk-checker-fields">
          {FIELDS.map((field) => (
            <label className="risk-checker-field" key={field.key}>
              <span>{field.label} <small>{field.unit}</small></span>
              <input
                type="number"
                inputMode="decimal"
                value={values[field.key]}
                onChange={update(field.key)}
                step={field.step}
                min={field.min}
                max={field.max}
                required
              />
            </label>
          ))}
        </div>
        <button className="risk-checker-submit" type="submit" disabled={state === 'loading'}>
          {state === 'loading' ? 'Scoring…' : 'Score risk'}
        </button>
      </form>
      {state === 'error' && <p className="demo-note">The model did not respond. Check the values and try again.</p>}
      {result && (
        <div className="risk-checker-result">
          <div className="risk-checker-score">
            <strong>{result.risk_score.toFixed(2)}</strong>
            <span className={`risk-level-badge ${result.risk_level.toLowerCase()}`}>{result.risk_level}</span>
          </div>
          <div className="risk-checker-copy">
            <h3>{result.risk_type.replaceAll('_', ' ')} risk · {result.model}</h3>
            <p>
              LOW below {result.low_risk_threshold.toFixed(2)}, HIGH from {result.high_risk_threshold.toFixed(2)}.
              {' '}{result.data_notice}
            </p>
          </div>
        </div>
      )}
    </section>
  )
}

export default RiskChecker
