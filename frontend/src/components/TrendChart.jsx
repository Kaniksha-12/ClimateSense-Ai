import { LineChart } from 'lucide-react'
import ResourceState from './ResourceState.jsx'

const WIDTH = 760
const HEIGHT = 190
const PADDING = { top: 14, right: 12, bottom: 22, left: 34 }

function TrendChart({ resource }) {
  const items = resource.data?.items ?? []
  const points = items.filter((item) => typeof item.risk_score === 'number')

  let body = null
  if (points.length > 1) {
    const innerWidth = WIDTH - PADDING.left - PADDING.right
    const innerHeight = HEIGHT - PADDING.top - PADDING.bottom
    const x = (index) => PADDING.left + (index / (points.length - 1)) * innerWidth
    const y = (value) => PADDING.top + (1 - value) * innerHeight
    const line = points.map((point, index) => `${index === 0 ? 'M' : 'L'}${x(index).toFixed(1)},${y(point.risk_score).toFixed(1)}`).join(' ')
    const area = `${line} L${x(points.length - 1).toFixed(1)},${(HEIGHT - PADDING.bottom).toFixed(1)} L${x(0).toFixed(1)},${(HEIGHT - PADDING.bottom).toFixed(1)} Z`
    const high = points.filter((point) => point.risk_level === 'HIGH').length

    body = (
      <>
        <svg className="trend-chart-svg" viewBox={`0 0 ${WIDTH} ${HEIGHT}`} role="img" aria-label={`Flood-risk score for ${resource.data.location} over ${points.length} days`}>
          <defs>
            <linearGradient id="trendFill" x1="0" x2="0" y1="0" y2="1">
              <stop offset="0%" stopColor="#5d8a68" stopOpacity="0.28" />
              <stop offset="100%" stopColor="#5d8a68" stopOpacity="0.02" />
            </linearGradient>
          </defs>
          {[0.35, 0.7].map((threshold) => (
            <line key={threshold} x1={PADDING.left} x2={WIDTH - PADDING.right} y1={y(threshold)} y2={y(threshold)} className="trend-threshold" />
          ))}
          <path d={area} fill="url(#trendFill)" />
          <path d={line} className="trend-line trend-line-animated" pathLength="1" />
          <text x={PADDING.left} y={PADDING.top + 4} className="trend-axis-label">{points[0].date}</text>
          <text x={WIDTH - PADDING.right} y={PADDING.top + 4} textAnchor="end" className="trend-axis-label">{points[points.length - 1].date}</text>
          <text x={PADDING.left} y={HEIGHT - 6} className="trend-axis-label">HIGH ≥ 0.70</text>
          <text x={WIDTH - PADDING.right} y={HEIGHT - 6} textAnchor="end" className="trend-axis-label">{high} high-risk days</text>
        </svg>
      </>
    )
  }

  return (
    <section className="dashboard-section" id="trend" aria-labelledby="trend-title">
      <div className="section-heading">
        <div><span className="section-kicker">MODEL HISTORY</span><h2 id="trend-title">Flood-risk score, last 90 days</h2></div>
        <span className="section-location">{resource.data?.location ?? 'Delhi'}</span>
      </div>
      <ResourceState
        status={resource.status}
        errorMessage="Unable to load the risk history."
        onRetry={resource.retry}
        loadingMessage="Scoring the historical weather series..."
      >
        {body ?? (
          <div className="empty-state">
            <LineChart size={18} aria-hidden="true" />
            <strong>Not enough history</strong>
            <span>The model needs at least two scored days to draw the series.</span>
          </div>
        )}
      </ResourceState>
      {resource.status === 'success' && <p className="demo-note">{resource.data?.source}</p>}
    </section>
  )
}

export default TrendChart
