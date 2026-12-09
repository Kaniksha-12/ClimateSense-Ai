import { MapPin } from 'lucide-react'
import AlertList from '../components/AlertList.jsx'
import AmbientBackground from '../components/AmbientBackground.jsx'
import CityStrip from '../components/CityStrip.jsx'
import DetailsCard from '../components/DetailsCard.jsx'
import Header from '../components/Header.jsx'
import MapPanel from '../components/MapPanel.jsx'
import Navigation from '../components/Navigation.jsx'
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
} from '../services/api.js'

function Dashboard() {
  const health = useApiResource(getHealth)
  const gis = useApiResource(getGIS)
  const conditions = useApiResource(getConditions)
  const risks = useApiResource(getRisks)
  const alerts = useApiResource(getAlerts)
  const history = useApiResource(getHistory)
  const model = useApiResource(getModelInfo)

  useScrollEffects()

  const apiStatus = health.status === 'loading'
    ? 'connecting'
    : health.data?.status === 'ok' ? 'connected' : 'unavailable'

  const cityCount = risks.data?.items?.length ?? 9

  return (
    <div className="app-shell">
      <AmbientBackground />
      <a className="skip-link" href="#main-content">Skip to dashboard</a>
      <Header apiStatus={apiStatus} onRetry={health.retry} />
      <div className="dashboard-layout">
        <aside className="sidebar">
          <span className="sidebar-label">INTELLIGENCE HUB</span>
          <Navigation />
          <div className="sidebar-note">
            <span className="sidebar-note-mark"><MapPin size={15} aria-hidden="true" /></span>
            <span><strong>{conditions.data?.location ?? 'Delhi, NCT of Delhi'}</strong><small>Live observation</small></span>
          </div>
        </aside>

        <main className="main-content" id="main-content">
          <span className="scroll-progress" aria-hidden="true" />
          <CinematicJourney risks={risks} />
          <div data-reveal><CityStrip resource={risks} /></div>
          <div className="panel-grid" data-reveal>
            <TrendCard resource={history} />
            <div className="panel-stack">
              <DetailsCard conditions={conditions} model={model} risks={risks} />
            </div>
          </div>
          <div data-reveal><QuoteCard cities={cityCount} /></div>
          <div data-reveal><RiskChecker /></div>
          <div data-reveal><MapPanel resource={gis} /></div>
          <div data-reveal><AlertList resource={alerts} /></div>
          <footer className="page-footer">
            <span>ClimateSense AI <span className="footer-divider">/</span> India Water Intelligence</span>
            <span>Model trained on synthetic demo labels · live weather inputs</span>
          </footer>
        </main>
      </div>
    </div>
  )
}

export default Dashboard
