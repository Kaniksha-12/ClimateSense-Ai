import { Layers3, Map } from 'lucide-react'
import ResourceState from './ResourceState.jsx'

function MapPanel({ resource }) {
  const geoJson = resource.data?.data
  const featureCount = Array.isArray(geoJson?.features) ? geoJson.features.length : null
  const available = resource.data?.status === 'ok'

  return (
    <section className="dashboard-section" id="gis-map" aria-labelledby="map-title">
      <div className="ig-section-head">
        <div className="ig-head-row">
          <span className="ig-kicker">The map</span>
          <span className="integration-tag"><Layers3 size={13} aria-hidden="true" /> GIS STATUS</span>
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
          <div className="map-visual" aria-hidden="true"><span className="map-symbol"><Map size={24} strokeWidth={1.5} /></span></div>
          <div className="map-copy">
            <span className={`map-status ${available ? 'ready' : ''}`}><span /> {available ? 'GeoJSON layer received' : 'No layer connected'}</span>
            <h3>{available ? 'City layer, nine points' : 'Geospatial layer unavailable'}</h3>
            <p>{available
              ? 'Each dot is a city with today\'s index. The layer is a plain GeoJSON file served by the API.'
              : resource.data?.message ?? 'Waiting for the GIS service response.'}</p>
            {available && (
              <span className="map-meta">
                {geoJson?.type ?? 'GeoJSON'}{featureCount === null ? '' : ` · ${featureCount} features`}
              </span>
            )}
          </div>
        </div>
      </ResourceState>
    </section>
  )
}

export default MapPanel
