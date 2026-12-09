import { CloudRain, Droplets, MapPin, Wind } from 'lucide-react'

function SkyHero({ conditions, risks }) {
  const top = risks.data?.items?.[0]
  const temp = conditions.data?.temperature
  const condition = conditions.data
    ? (conditions.data.rainfall > 0 ? 'Rain today' : 'Dry today')
    : 'Connecting'

  return (
    <section className="sky-hero" id="overview" aria-labelledby="hero-title">
      <div className="sky-hero-photo" aria-hidden="true" />
      <div className="sky-hero-shade" aria-hidden="true" />
      <div className="sky-hero-top">
        <span className="sky-location"><MapPin size={14} aria-hidden="true" /> {conditions.data?.location ?? 'Delhi, NCT of Delhi'}</span>
        <span className="sky-live"><span aria-hidden="true" /> Live weather</span>
      </div>
      <div className="sky-hero-main">
        <div className="sky-hero-copy">
          <span className="section-kicker">TODAY&apos;S WATER INTELLIGENCE</span>
          <h1 id="hero-title">Read the water.<br />Anticipate the risk.</h1>
          <p>Live conditions, a trained flood-risk model and every scored city in one view.</p>
        </div>
        <div className="sky-temp">
          <span className="sky-temp-icon"><CloudRain size={26} aria-hidden="true" /></span>
          <div>
            <div className="sky-temp-value">{temp === undefined || temp === null ? '—' : temp.toFixed(1)}<span>°C</span></div>
            <span className="sky-temp-label">{condition}</span>
          </div>
        </div>
      </div>
      <div className="sky-hero-foot">
        <span className="sky-chip"><Droplets size={13} aria-hidden="true" /> {conditions.data?.humidity?.toFixed(0) ?? '—'}% humidity</span>
        <span className="sky-chip"><Wind size={13} aria-hidden="true" /> {conditions.data?.wind_speed?.toFixed(1) ?? '—'} m/s wind</span>
        <span className="sky-chip"><CloudRain size={13} aria-hidden="true" /> {conditions.data?.rainfall?.toFixed(1) ?? '—'} mm rain</span>
        <span className="sky-chip sky-chip-alert">
          Highest risk now: <strong>{top ? top.location.split(',')[0] + ' ' + top.risk_score.toFixed(2) + ' ' + top.risk_level : '—'}</strong>
        </span>
      </div>
    </section>
  )
}

export default SkyHero
