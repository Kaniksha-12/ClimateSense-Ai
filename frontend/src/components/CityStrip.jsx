import { ArrowDownRight, ArrowUpRight } from 'lucide-react'
import ResourceState from './ResourceState.jsx'

function CityStrip({ resource }) {
  const cities = resource.data?.items ?? []

  return (
    <section className="dashboard-section" id="cities" aria-labelledby="cities-title">
      <div className="ig-section-head">
        <span className="ig-kicker">City risk</span>
        <h2 id="cities-title" className="ig-headline">Nine cities, nine numbers, all of them low in December.</h2>
        <p className="ig-lede">
          Each city is scored against its own 2000 to 2023 rainfall and soil moisture, so Mumbai is
          never compared with Jaipur. In December the monsoon is gone, so most cities sit at zero.
          That is the honest reading, and the replay further down shows what the same index does on
          days when it really flooded.
        </p>
        <span className="aside-note">
          <ArrowDownRight size={16} aria-hidden="true" />
          nine zeros in a row. we checked twice. it is still december.
        </span>
      </div>
      <ResourceState status={resource.status} errorMessage="Unable to load the city scores." onRetry={resource.retry} loadingMessage="Scoring live conditions...">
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
              <div className="ig-chips">
                <span>{city.temperature === null || city.temperature === undefined ? '—' : city.temperature.toFixed(0) + '°C'}</span>
                <span>{city.humidity === null || city.humidity === undefined ? '—' : city.humidity.toFixed(0) + '% RH'}</span>
                <span>{city.rainfall === null || city.rainfall === undefined ? '—' : city.rainfall.toFixed(1) + 'mm'}</span>
              </div>
              <span className="ig-corner" aria-hidden="true"><ArrowUpRight size={15} /></span>
            </article>
          ))}
        </div>
      </ResourceState>
      {resource.status === 'success' && <p className="ig-source">Live weather from Open-Meteo. Index from NASA POWER rainfall and soil moisture, ranked against each city's own 2000 to 2023 record.</p>}
    </section>
  )
}

export default CityStrip
