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
    const x = (index) => PAD.left + (index / (items.length - 1)) * innerW
    const yRisk = (value) => PAD.top + (1 - value) * innerH
    const yTemp = (value) => PAD.top + (1 - (value - tMin) / (tMax - tMin)) * innerH

    const riskLine = items.map((item, index) => (index === 0 ? 'M' : 'L') + x(index).toFixed(1) + ',' + yRisk(item.risk_score).toFixed(1)).join(' ')
    const riskArea = riskLine + ' L' + x(items.length - 1).toFixed(1) + ',' + (HEIGHT - PAD.bottom) + ' L' + PAD.left + ',' + (HEIGHT - PAD.bottom) + ' Z'
    const tempLine = items.map((item, index) => (index === 0 ? 'M' : 'L') + x(index).toFixed(1) + ',' + yTemp(item.temperature).toFixed(1)).join(' ')

    chart = (
      <svg className="trend-svg" viewBox={'0 0 ' + WIDTH + ' ' + HEIGHT} role="img" aria-label={'Delhi temperature and model risk score over the last ' + items.length + ' days'}>
        <defs>
          <linearGradient id="riskArea" x1="0" x2="0" y1="0" y2="1">
            <stop offset="0%" stopColor="#35d6e8" stopOpacity="0.30" />
            <stop offset="100%" stopColor="#35d6e8" stopOpacity="0.02" />
          </linearGradient>
        </defs>
        {[0.35, 0.7].map((threshold) => (
          <line key={threshold} x1={PAD.left} x2={WIDTH - PAD.right} y1={yRisk(threshold)} y2={yRisk(threshold)} className="trend-threshold" />
        ))}
        <path d={riskArea} fill="url(#riskArea)" />
        <path d={riskLine} className="trend-line trend-line-animated" pathLength="1" />
        <path d={tempLine} className="trend-temp" pathLength="1" />
        <text x={PAD.left} y={PAD.top - 2} className="trend-axis-label">{items[0].date.slice(5)}</text>
        <text x={WIDTH - PAD.right} y={PAD.top - 2} textAnchor="end" className="trend-axis-label">{items[items.length - 1].date.slice(5)}</text>
        <text x={PAD.left} y={HEIGHT - 8} className="trend-axis-label">{'risk 0-1 · temp ' + tMin.toFixed(0) + '-' + tMax.toFixed(0) + '°C'}</text>
      </svg>
    )
  }

  return (
    <section className="panel-card trend-card" aria-labelledby="trend-title">
      <div className="panel-head">
        <div><span className="section-kicker">MODEL HISTORY</span><h2 id="trend-title">Temperature &amp; flood risk, 90 days</h2></div>
        <span className="panel-tag"><TrendingUp size={13} aria-hidden="true" /> Delhi</span>
      </div>
      <ResourceState status={resource.status} errorMessage="Unable to load the history." onRetry={resource.retry} loadingMessage="Scoring the historical series...">
        {chart ?? <div className="empty-state"><strong>Not enough history</strong><span>Two scored days are needed to draw the trend.</span></div>}
      </ResourceState>
      <div className="trend-legend">
        <span><i className="legend-dot risk" aria-hidden="true" /> Model risk score</span>
        <span><i className="legend-dot temp" aria-hidden="true" /> Temperature</span>
      </div>
      {resource.status === 'success' && <p className="demo-note">{resource.data?.source}</p>}
    </section>
  )
}

export default TrendCard
