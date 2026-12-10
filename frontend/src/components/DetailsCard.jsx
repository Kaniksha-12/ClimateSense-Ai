import { CloudRain, Compass, Droplets, Gauge, Thermometer, Wind } from 'lucide-react'

function DetailsCard({ conditions, model, risks }) {
  const c = conditions.data
  const top = risks.data?.items?.[0]
  const meta = model.data

  const rows = [
    { icon: Thermometer, label: 'Temperature', value: c ? c.temperature.toFixed(1) + ' °C' : '—' },
    { icon: Droplets, label: 'Humidity', value: c ? c.humidity.toFixed(0) + ' %' : '—' },
    { icon: Wind, label: 'Wind speed', value: c ? (c.wind_speed === undefined || c.wind_speed === null ? '—' : c.wind_speed.toFixed(1)) + ' m/s' : '—' },
    { icon: CloudRain, label: 'Rainfall today', value: c ? c.rainfall.toFixed(1) + ' mm' : '—' },
    { icon: Gauge, label: 'Pressure', value: c ? (c.pressure === undefined || c.pressure === null ? '—' : c.pressure.toFixed(1)) + ' kPa' : '—' },
    { icon: Compass, label: 'Flood-stress index, top city', value: top ? top.risk_score.toFixed(2) + ' ' + top.risk_level : '—' },
    { icon: Gauge, label: 'Screen score for that city', value: top && top.model_probability !== null && top.model_probability !== undefined ? (top.model_probability * 100).toFixed(1) + '% event-day' : '—' },
  ]

  return (
    <section className="panel-card details-card" aria-labelledby="details-title">
      <div className="panel-head">
        <div><span className="section-kicker">OBSERVATION</span><h2 id="details-title">Conditions &amp; model</h2></div>
      </div>
      <ul className="detail-list">
        {rows.map(({ icon: Icon, label, value }) => (
          <li key={label}>
            <span className="detail-icon"><Icon size={14} aria-hidden="true" /></span>
            <span className="detail-label">{label}</span>
            <span className="detail-value">{value}</span>
          </li>
        ))}
      </ul>
      <div className="detail-model">
        <strong>{top ? 'Rainfall + soil-moisture screen' : 'Flood-stress screen'}</strong>
        <span>{top && top.data_as_of ? 'NASA POWER record through ' + top.data_as_of : 'loading the screen'}</span>
        <small>Index: 7-day rain 60%, 30-day rain 25%, 1-day rain 15%, scaled by root-zone soil moisture. LOW &lt; 0.55, MEDIUM 0.55-0.80, HIGH &ge; 0.80.</small>
      </div>
    </section>
  )
}

export default DetailsCard
