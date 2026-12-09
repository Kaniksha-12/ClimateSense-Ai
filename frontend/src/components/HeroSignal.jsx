function HeroSignal({ resource }) {
  const top = resource.data?.items?.[0]
  const level = top?.risk_level?.toLowerCase() ?? ''

  return (
    <div className="hero-signal" role="status" aria-live="polite">
      <div className="hero-radar" aria-hidden="true">
        <span className="radar-halo" />
        <span className="radar-ring ring-1" />
        <span className="radar-ring ring-2" />
        <span className="radar-ring ring-3" />
        <span className="radar-core">{top ? top.risk_score.toFixed(2) : '—'}</span>
      </div>
      <div className="hero-signal-copy">
        <span className="hero-signal-label">Highest risk right now</span>
        <strong>{top ? top.location : 'Loading cities'}</strong>
        <span className={`risk-level-badge ${level}`}>{top?.risk_level ?? '—'}</span>
        <small>Model score from the latest observation</small>
      </div>
    </div>
  )
}

export default HeroSignal
