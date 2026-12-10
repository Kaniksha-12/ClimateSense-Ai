import { ArrowUpRight } from 'lucide-react'
import ResourceState from './ResourceState.jsx'

function CityStrip({ resource }) {
  const cities = resource.data?.items ?? []

  return (
    <section className="dashboard-section" id="cities" aria-labelledby="cities-title">
      <div className="ig-section-head">
        <span className="ig-kicker">Nine cities · live stress screen</span>
        <h2 id="cities-title" className="ig-headline">Where the ground is holding water right now.</h2>
        <p className="ig-lede">
          Every city is scored on its own rainfall and soil-moisture record. A quiet month reads low
          everywhere, which is the honest answer; the documented-event replay below shows what the
          same index does on real flood days.
        </p>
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
      {resource.status === 'success' && <p className="ig-source">{resource.data?.source}</p>}
    </section>
  )
}

export default CityStrip
