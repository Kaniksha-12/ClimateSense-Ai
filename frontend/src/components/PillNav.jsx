import { useState } from 'react'
import { Activity, ArrowUpRight, Menu, X } from 'lucide-react'

const LINKS = [
  { label: 'Overview', href: '#top' },
  { label: 'City risk', href: '#cities' },
  { label: 'Run the model', href: '#risk-checker' },
  { label: 'GIS & flood map', href: '#gis-map' },
  { label: 'Alerts', href: '#alerts' },
]

function PillNav({ apiStatus }) {
  const [open, setOpen] = useState(false)
  const statusLabel = apiStatus === 'connected' ? 'Live' : apiStatus === 'loading' ? 'Connecting' : 'Offline'

  return (
    <div className="pill-nav-wrap">
      <nav className={'pill-nav' + (open ? ' is-open' : '')} aria-label="Sections">
        <a className="pill-brand" href="#top" aria-label="ClimateSense AI">
          <span className="pill-brand-mark"><Activity size={17} strokeWidth={2.2} aria-hidden="true" /></span>
          <span className="pill-brand-text">ClimateSense<em>AI</em></span>
        </a>
        <div className="pill-links">
          {LINKS.map((link) => (
            <a key={link.href} href={link.href} onClick={() => setOpen(false)}>{link.label}</a>
          ))}
        </div>
        <a className="pill-cta" href="#risk-checker">
          <span className={'pill-dot ' + apiStatus} aria-hidden="true" />
          {statusLabel} · NASA POWER
          <ArrowUpRight size={14} aria-hidden="true" />
        </a>
        <button
          className="pill-burger"
          type="button"
          aria-expanded={open}
          aria-label={open ? 'Close menu' : 'Open menu'}
          onClick={() => setOpen((value) => !value)}
        >
          {open ? <X size={18} aria-hidden="true" /> : <Menu size={18} aria-hidden="true" />}
        </button>
      </nav>
    </div>
  )
}

export default PillNav
