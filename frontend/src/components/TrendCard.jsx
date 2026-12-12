import { TrendingUp } from 'lucide-react'
import ResourceState from './ResourceState.jsx'

const WIDTH = 720
const HEIGHT = 210
const PAD = { top: 18, right: 16, bottom: 28, left: 34 }

function TrendCard({ resource }) {
  const data = resource.data
  const items = data?.items ?? []
  const cityName = data ? data.location.split(',')[0] : 'the city'
  const window = data?.window
  let chart = null

  if (items.length > 2) {
    const innerW = WIDTH - PAD.left - PAD.right
    const innerH = HEIGHT - PAD.top - PAD.bottom
    const x = (index) => PAD.left + (index / (items.length - 1)) * innerW
    const y = (value) => PAD.top + (1 - value) * innerH
    const line = items.map((item, index) => (index === 0 ? 'M' : 'L') + x(index).toFixed(1) + ',' + y(item.index).toFixed(1)).join(' ')
    const eventDays = items.map((item, index) => ({ ...item, index })).filter((item) => item.documented_event_day)

    chart = (
      <svg
        className="trend-svg"
        viewBox={'0 0 ' + WIDTH + ' ' + HEIGHT}
        role="img"
        aria-label={`Flood-stress index for ${cityName} over ${items.length} days, with ${eventDays.length} documented flood days marked`}
      >
        <line x1={PAD.left} y1={y(0.55)} x2={WIDTH - PAD.right} y2={y(0.55)} className="trend-threshold" />
        <path d={line} className="trend-index" pathLength="1" />
        {eventDays.map((item) => (
          <g key={item.date}>
            <circle cx={x(item.index)} cy={y(item.index)} r="5.5" className="trend-event-dot">
              <title>{`${item.date} · documented flood day · index ${item.index.toFixed(2)}`}</title>
            </circle>
            <rect
              x={(x(item.index) - 1.6).toFixed(1)}
              y={(HEIGHT - PAD.bottom + 3).toFixed(1)}
              width="3.2"
              height="9"
              className="trend-event-tick"
            />
          </g>
        ))}
        <text x={PAD.left} y={PAD.top - 4} className="trend-axis-label">{items[0].date}</text>
        <text x={WIDTH - PAD.right} y={PAD.top - 4} textAnchor="end" className="trend-axis-label">{items[items.length - 1].date}</text>
        <text x={PAD.left} y={HEIGHT - 8} className="trend-axis-label">index 0 to 1 · dashed line 0.55 (MEDIUM)</text>
      </svg>
    )
  }

  return (
    <section className="panel-card trend-card" aria-labelledby="trend-title">
      <div className="panel-head">
        <div>
          <span className="section-kicker">History</span>
          <h2 id="trend-title">{data ? `${cityName}, ${window?.days ?? 0} days` : 'Index history'}</h2>
        </div>
        <span className="panel-tag"><TrendingUp size={13} aria-hidden="true" /> {data ? data.city : '—'}</span>
      </div>
      <ResourceState status={resource.status} errorMessage="Unable to load the history." onRetry={resource.retry} loadingMessage="Loading the daily series...">
        {chart ?? <div className="empty-state"><strong>Not enough history</strong><span>Two days are needed to draw the chart.</span></div>}
      </ResourceState>
      <div className="trend-legend">
        <span><i className="legend-dot risk" aria-hidden="true" /> flood-stress index</span>
        <span><i className="legend-dot event" aria-hidden="true" /> documented flood day</span>
      </div>
      <p className="demo-note">
        {data
          ? `${window?.start} to ${window?.end}: the ${window?.days} days ending on ${data.record?.wettest_day}, ${cityName}'s wettest day in the 2000-2023 record. ${data.event_days} documented flood days in the window.`
          : 'Reading the bundled 2000-2023 index series.'}
      </p>
    </section>
  )
}

export default TrendCard
