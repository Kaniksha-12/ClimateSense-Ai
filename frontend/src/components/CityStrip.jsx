import { useCallback, useEffect, useRef, useState } from 'react'
import { ArrowDownRight, ArrowUpRight } from 'lucide-react'
import ResourceState from './ResourceState.jsx'
import { getSeason } from '../services/api.js'

const TYPICAL_MONTH = 7

function CityStrip({ resource }) {
  const [mode, setMode] = useState('today')
  const [season, setSeason] = useState({ status: 'idle', data: null })
  const mounted = useRef(true)
  const seasonState = useRef('idle')

  useEffect(() => () => { mounted.current = false }, [])

  const loadTypical = useCallback(() => {
    setMode('typical')
    if (seasonState.current === 'success' || seasonState.current === 'loading') return
    seasonState.current = 'loading'
    setSeason({ status: 'loading', data: null })
    getSeason(TYPICAL_MONTH)
      .then((data) => {
        seasonState.current = 'success'
        if (mounted.current) setSeason({ status: 'success', data })
      })
      .catch(() => {
        seasonState.current = 'error'
        if (mounted.current) setSeason({ status: 'error', data: null })
      })
  }, [])

  const retryTypical = useCallback(() => {
    seasonState.current = 'idle'
    loadTypical()
  }, [loadTypical])

  const showingTypical = mode === 'typical'
  const todayCities = resource.data?.items ?? []
  const typicalCities = season.data?.items ?? []
  const cities = showingTypical
    ? typicalCities.map((item) => ({
        location: item.location,
        risk_score: item.median_index,
        risk_level: item.level,
        p90: item.p90_index,
        days: item.days,
      }))
    : todayCities
  const status = showingTypical ? season.status : resource.status
  const retry = showingTypical ? retryTypical : resource.retry

  return (
    <section className="dashboard-section" id="cities" aria-labelledby="cities-title">
      <div className="ig-section-head">
        <span className="ig-kicker">City risk</span>
        <h2 id="cities-title" className="ig-headline">
          {showingTypical
            ? 'Nine cities on a typical July day.'
            : 'Nine cities, nine numbers, all of them low in December.'}
        </h2>
        <p className="ig-lede">
          {showingTypical
            ? `The median index over every July day from 2000 to 2023, per city. This is a climatology: what a normal July looks like, not what today is doing and not a forecast.`
            : `Each city is scored against its own 2000 to 2023 rainfall and soil moisture, so Mumbai is never compared with Jaipur. In December the monsoon is gone, so most cities sit at zero. That is the honest reading, and the replay further down shows what the same index does on days when it really flooded.`}
        </p>
        <div className="ig-toggle" role="group" aria-label="Which day to show">
          <button
            type="button"
            className={showingTypical ? '' : 'is-on'}
            aria-pressed={!showingTypical}
            onClick={() => setMode('today')}
          >
            Today
          </button>
          <button
            type="button"
            className={showingTypical ? 'is-on' : ''}
            aria-pressed={showingTypical}
            onClick={loadTypical}
          >
            Typical July
          </button>
        </div>
        {showingTypical ? (
          <span className="aside-note">
            <ArrowDownRight size={16} aria-hidden="true" />
            the same nine cities, on the day the monsoon is supposed to be doing its job.
          </span>
        ) : (
          <span className="aside-note">
            <ArrowDownRight size={16} aria-hidden="true" />
            nine zeros in a row. we checked twice. it is still december.
          </span>
        )}
      </div>
      <ResourceState
        status={status}
        errorMessage={showingTypical ? 'Unable to load the July climatology.' : 'Unable to load the city scores.'}
        onRetry={retry}
        loadingMessage={showingTypical ? 'Averaging 24 Julys...' : 'Scoring live conditions...'}
      >
        <div className="ig-grid ig-grid--cities" role="list">
          {cities.map((city, index) => (
            <article className={'ig-card ig-city level-' + city.risk_level.toLowerCase()} key={city.location} role="listitem">
              <div className="ig-card-top">
                <span className="ig-num">{String(index + 1).padStart(2, '0')} /</span>
                <span className={'ig-badge ' + city.risk_level.toLowerCase()}>{city.risk_level}</span>
              </div>
              <h3 className="ig-card-title">{city.location.split(',')[0]}</h3>
              <span className="ig-card-sub">{city.location.split(',').slice(1).join(',').trim()}</span>
              <div className="ig-score">{city.risk_score.toFixed(2)}<small> index</small></div>
              {showingTypical ? (
                <div className="ig-chips">
                  <span>{Math.round((city.p90 ?? 0) * 100)} / 100 on a wet July day</span>
                  <span>{city.days} July days</span>
                </div>
              ) : (
                <div className="ig-chips">
                  <span>{city.temperature === null || city.temperature === undefined ? '—' : city.temperature.toFixed(0) + '°C'}</span>
                  <span>{city.humidity === null || city.humidity === undefined ? '—' : city.humidity.toFixed(0) + '% RH'}</span>
                  <span>{city.rainfall === null || city.rainfall === undefined ? '—' : city.rainfall.toFixed(1) + 'mm'}</span>
                </div>
              )}
              <span className="ig-corner" aria-hidden="true"><ArrowUpRight size={15} /></span>
            </article>
          ))}
        </div>
      </ResourceState>
      {status === 'success' && (
        <p className="ig-source">
          {showingTypical
            ? 'Median of every July day in the bundled 2000-2023 NASA POWER record, per city. A climatology, not a forecast.'
            : "Live weather from Open-Meteo. Index from NASA POWER rainfall and soil moisture, ranked against each city's own 2000 to 2023 record."}
        </p>
      )}
    </section>
  )
}

export default CityStrip
