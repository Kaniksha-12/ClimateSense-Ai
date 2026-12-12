import { Layers3 } from 'lucide-react'
import ResourceState from './ResourceState.jsx'
import { INDIA_PATH, INDIA_VIEWBOX } from '../data/indiaMap.js'

// The outline's city anchors sit on a plain equirectangular grid at 33 px per degree,
// so a GeoJSON point lands in the same place the scroll-journey pins do.
const LON0 = 77.209
const LAT0 = 28.6139
const SCALE = 33
const X0 = 336.9
const Y0 = 293.2

const LEVELS = [
  { key: 'high', label: 'HIGH', range: '0.80 and up' },
  { key: 'medium', label: 'MEDIUM', range: '0.55 to 0.80' },
  { key: 'low', label: 'LOW', range: 'under 0.55' },
]

function project(coordinates) {
  const [lon, lat] = coordinates
  return { x: X0 + SCALE * (lon - LON0), y: Y0 - SCALE * (lat - LAT0) }
}

function MapPanel({ resource }) {
  const features = resource.data?.data?.features ?? []
  const available = resource.data?.status === 'ok' && features.length > 0
  const asOf = features[0]?.properties?.data_as_of
  const loudest = [...features]
    .sort((a, b) => b.properties.risk_score - a.properties.risk_score)
    .slice(0, 3)

  return (
    <section className="dashboard-section" id="gis-map" aria-labelledby="map-title">
      <div className="ig-section-head">
        <div className="ig-head-row">
          <span className="ig-kicker">The map</span>
          <span className="integration-tag"><Layers3 size={13} aria-hidden="true" /> GEOJSON / API</span>
        </div>
        <h2 id="map-title" className="ig-headline ig-headline--sm">The same nine cities, on a map.</h2>
      </div>
      <ResourceState
        status={resource.status}
        errorMessage="Unable to load GIS output. Please try again."
        onRetry={resource.retry}
        loadingMessage="Loading GIS output..."
      >
        <div className={`map-panel ${available ? 'map-available' : 'map-unavailable'}`}>
          <div className="map-visual">
            {available ? (
              <>
                <svg
                  className="map-svg"
                  viewBox={INDIA_VIEWBOX}
                  role="img"
                  aria-label={`India outline with ${features.length} cities, each dot coloured by its flood-stress level`}
                >
                  <path d={INDIA_PATH} className="map-outline" />
                  {features.map((feature) => {
                    const point = project(feature.geometry.coordinates)
                    const level = String(feature.properties.risk_level || 'LOW').toLowerCase()
                    const score = Number(feature.properties.risk_score).toFixed(2)
                    return (
                      <g key={feature.properties.location}>
                        <circle cx={point.x} cy={point.y} r="38" className={`map-dot-halo ${level}`} />
                        <circle cx={point.x} cy={point.y} r="22" className={`map-dot ${level}`} />
                        <title>{`${feature.properties.location}: index ${score} ${feature.properties.risk_level}`}</title>
                      </g>
                    )
                  })}
                </svg>
                <ul className="map-legend">
                  {LEVELS.map((level) => (
                    <li key={level.key}>
                      <i className={`map-legend-dot ${level.key}`} aria-hidden="true" />
                      <span>{level.label} <small>{level.range}</small></span>
                    </li>
                  ))}
                </ul>
              </>
            ) : (
              <span className="map-symbol" aria-hidden="true">—</span>
            )}
          </div>
          <div className="map-copy">
            <span className={`map-status ${available ? 'ready' : ''}`}><span /> {available ? 'GeoJSON layer received' : 'No layer connected'}</span>
            <h3>{available ? `${features.length} cities, drawn from /api/gis` : 'Geospatial layer unavailable'}</h3>
            <p>
              {available
                ? 'Each dot is a city at its own coordinates, coloured by the index the API returns for it. Hover a dot for the number.'
                : resource.data?.message ?? 'Waiting for the GIS service response.'}
            </p>
            {available && (
              <ol className="map-ranked">
                {loudest.map((feature) => (
                  <li key={feature.properties.location}>
                    <span>{feature.properties.location.split(',')[0]}</span>
                    <strong>{Number(feature.properties.risk_score).toFixed(2)}</strong>
                    <em className={`level-${String(feature.properties.risk_level).toLowerCase()}`}>{feature.properties.risk_level}</em>
                  </li>
                ))}
              </ol>
            )}
            <span className="map-meta">
              {available
                ? `${resource.data?.data?.type ?? 'GeoJSON'} · ${features.length} features${asOf ? ` · NASA POWER record through ${asOf}` : ''}`
                : 'The map draws as soon as the layer arrives.'}
            </span>
          </div>
        </div>
      </ResourceState>
    </section>
  )
}

export default MapPanel
