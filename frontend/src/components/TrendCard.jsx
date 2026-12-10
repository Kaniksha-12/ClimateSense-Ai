import { TrendingUp } from 'lucide-react'
import ResourceState from './ResourceState.jsx'

const WIDTH = 720
const HEIGHT = 210
const PAD = { top: 16, right: 14, bottom: 26, left: 30 }

function TrendCard({ resource }) {
  const items = resource.data?.items ?? []
  let chart = null

  if (items.length > 2) {
    const innerW = WIDTH - PAD.left - PAD.right
    const innerH = HEIGHT - PAD.top - PAD.bottom
    const temps = items.map((item) => item.temperature)
    const tMin = Math.min(...temps) - 2
    const tMax = Math.max(...temps) + 2
    const rainMax = Math.max(1, ...items.map((item) => item.rainfall ?? 0))
    const x = (index) => PAD.left + (index / (items.length - 1)) * innerW
    const yTemp = (value) => PAD.top + (1 - (value - tMin) / (tMax - tMin)) * innerH
    const barW = Math.max(1, innerW / items.length - 1)
    const tempLine = items.map((item, index) => (index === 0 ? 'M' : 'L') + x(index).toFixed(1) + ',' + yTemp(item.temperature).toFixed(1)).join(' ')

    chart = (
      <svg className="trend-svg" viewBox={'0 0 ' + WIDTH + ' ' + HEIGHT} role="img" aria-label={'Delhi rainfall and temperature over the last ' + items.length + ' days'}>
        {items.map((item, index) => {
          const height = ((item.rainfall ?? 0) / rainMax) * innerH
          return (
            <rect
              key={item.date}
              x={(x(index) - barW / 2).toFixed(1)}
              y={(HEIGHT - PAD.bottom - height).toFixed(1)}
              width={barW.toFixed(1)}
              height={Math.max(0.6, height).toFixed(1)}
              className="trend-rain-bar"
            />
          )
        })}
        <path d={tempLine} className="trend-temp" pathLength="1" />
        <text x={PAD.left} y={PAD.top - 2} className="trend-axis-label">{items[0].date.slice(5)}</text>
        <text x={WIDTH - PAD.right} y={PAD.top - 2} textAnchor="end" className="trend-axis-label">{items[items.length - 1].date.slice(5)}</text>
        <text x={PAD.left} y={HEIGHT - 8} className="trend-axis-label">{'rain 0-' + rainMax.toFixed(0) + 'mm · temp ' + tMin.toFixed(0) + '-' + tMax.toFixed(0) + '°C'}</text>
      </svg>
    )
  }

  return (
    <section className="panel-card trend-card" aria-labelledby="trend-title">
      <div className="panel-head">
        <div><span className="section-kicker">History</span><h2 id="trend-title">Delhi, last 90 days</h2></div>
        <span className="panel-tag"><TrendingUp size={13} aria-hidden="true" /> Delhi</span>
      </div>
      <ResourceState status={resource.status} errorMessage="Unable to load the history." onRetry={resource.retry} loadingMessage="Loading the daily series...">
        {chart ?? <div className="empty-state"><strong>Not enough history</strong><span>Two days are needed to draw the chart.</span></div>}
      </ResourceState>
      <div className="trend-legend">
        <span><i className="legend-dot risk" aria-hidden="true" /> rain (mm)</span>
        <span><i className="legend-dot temp" aria-hidden="true" /> temperature (°C)</span>
      </div>
      <p className="demo-note">Daily NASA POWER rainfall and temperature for Delhi.</p>
    </section>
  )
}

export default TrendCard
