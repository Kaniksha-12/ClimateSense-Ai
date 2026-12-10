import { CloudRain, Droplets, Thermometer } from 'lucide-react'
import ResourceState from './ResourceState.jsx'

function CityStrip({ resource }) {
  const cities = resource.data?.items ?? []

  return (
    <section className="dashboard-section" id="cities" aria-labelledby="cities-title">
      <div className="section-heading">
        <div><span className="section-kicker">NINE CITIES, LIVE</span><h2 id="cities-title">Flood stress right now</h2></div>
        <span className="section-count">{cities.length} scored</span>
      </div>
      <ResourceState status={resource.status} errorMessage="Unable to load the city scores." onRetry={resource.retry} loadingMessage="Scoring live conditions...">
        <div className="city-strip" role="list">
          {cities.map((city) => (
            <article className={'city-card level-' + city.risk_level.toLowerCase()} key={city.location} role="listitem">
              <div className="city-card-head">
                <span className="city-name">{city.location.split(',')[0]}</span>
                <span className={'risk-level-badge ' + city.risk_level.toLowerCase()}>{city.risk_level}</span>
              </div>
              <div className="city-score">{city.risk_score.toFixed(2)}<small> index</small></div>
              <div className="city-meta">
                <span><Thermometer size={11} aria-hidden="true" /> {city.temperature === null || city.temperature === undefined ? '—' : city.temperature.toFixed(0) + '°C'}</span>
                <span><Droplets size={11} aria-hidden="true" /> {city.humidity === null || city.humidity === undefined ? '—' : city.humidity.toFixed(0) + '%'}</span>
                <span><CloudRain size={11} aria-hidden="true" /> {city.rainfall === null || city.rainfall === undefined ? '—' : city.rainfall.toFixed(1) + 'mm'}</span>
              </div>
            </article>
          ))}
        </div>
      </ResourceState>
      {resource.status === 'success' && <p className="demo-note">{resource.data?.source}</p>}
    </section>
  )
}

export default CityStrip
