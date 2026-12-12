import { useCallback } from 'react'
import AlertList from '../components/AlertList.jsx'
import AmbientBackground from '../components/AmbientBackground.jsx'
import CityStrip from '../components/CityStrip.jsx'
import DetailsCard from '../components/DetailsCard.jsx'
import MapPanel from '../components/MapPanel.jsx'
import MethodNote from '../components/MethodNote.jsx'
import PillNav from '../components/PillNav.jsx'
import QuoteCard from '../components/QuoteCard.jsx'
import RiskChecker from '../components/RiskChecker.jsx'
import CinematicJourney from '../components/CinematicJourney.jsx'
import TrendCard from '../components/TrendCard.jsx'
import useApiResource from '../hooks/useApiResource.js'
import useScrollEffects from '../hooks/useScrollEffects.js'
import {
  getAlerts,
  getConditions,
  getGIS,
  getHealth,
  getHistory,
  getModelInfo,
  getRisks,
  getScreen,
} from '../services/api.js'

function Dashboard() {
  const health = useApiResource(getHealth)
  const gis = useApiResource(getGIS)
  const conditions = useApiResource(getConditions)
  const risks = useApiResource(getRisks)
  const alerts = useApiResource(getAlerts)
  const topCity = risks.data?.items?.[0]?.location
  const historyRequest = useCallback((options) => getHistory(topCity, options), [topCity])
  const history = useApiResource(historyRequest)
  const model = useApiResource(getModelInfo)
  const screen = useApiResource(getScreen)

  useScrollEffects()

  const apiStatus = health.status === 'loading'
    ? 'loading'
    : health.data?.status === 'ok' ? 'connected' : 'unavailable'

  const cityCount = risks.data?.items?.length ?? 9

  return (
    <div className="app-shell" id="top">
      <AmbientBackground />
      <a className="skip-link" href="#main-content">Skip to dashboard</a>
      <PillNav apiStatus={apiStatus} />

      <main className="main-content" id="main-content">
        <span className="scroll-progress" aria-hidden="true" />
        <CinematicJourney risks={risks} />

        <section className="band band-light band-seam-in-light">
          <CityStrip resource={risks} />
        </section>

        <section className="band band-dark band-seam-in">
          <MethodNote resource={screen} />
        </section>

        <section className="band band-dark band-dark--inset band-seam-out">
          <div className="ig-inset-grid">
            <div className="ig-inset"><RiskChecker screen={screen} /></div>
            <div className="ig-inset ig-inset--stack">
              <TrendCard resource={history} />
              <DetailsCard conditions={conditions} model={model} risks={risks} />
            </div>
          </div>
        </section>

        <section className="band band-light">
          <MapPanel resource={gis} />
          <AlertList resource={alerts} />
          <QuoteCard cities={cityCount} />
        </section>

        <footer className="page-footer">
          <span>ClimateSense AI <span className="footer-divider">/</span> India Water Intelligence</span>
          <span>Built with NASA POWER daily rainfall and the India Flood Inventory v3. A stress screen, not a flood forecast.</span>
        </footer>
      </main>
    </div>
  )
}

export default Dashboard
