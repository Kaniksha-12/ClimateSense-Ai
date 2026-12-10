import { Info } from 'lucide-react'

function formatPct(value) {
  return `${Math.round(value * 100)}%`
}

function MethodNote({ resource }) {
  const data = resource.data
  const indexStats = data?.backtest?.index_backtest
  const forest = data?.backtest?.metrics?.random_forest

  const tiles = [
    {
      label: 'Mean index, documented flood days',
      value: indexStats ? `${indexStats.mean_index_event_days.toFixed(2)} vs ${indexStats.mean_index_ordinary_days.toFixed(2)}` : '—',
      note: indexStats ? `${indexStats.event_days.toLocaleString()} event days vs ${(indexStats.scored_days - indexStats.event_days).toLocaleString()} ordinary days, 2000-2023` : 'loading',
    },
    {
      label: 'Days at MEDIUM or above',
      value: indexStats ? `${formatPct(indexStats.share_event_days_at_least_0_55)} vs ${formatPct(indexStats.share_ordinary_days_at_least_0_55)}` : '—',
      note: 'share of event days vs ordinary days',
    },
    {
      label: 'Screen model, 2019-2023 holdout',
      value: forest ? `${forest.roc_auc.toFixed(2)} ROC-AUC` : '—',
      note: forest ? `PR-AUC ${forest.pr_auc.toFixed(2)} against a ${forest.base_rate.toFixed(3)} base rate · ${formatPct(forest.recall_at_10pct_false_alarm)} recall at 10% false alarms` : 'loading',
    },
  ]

  return (
    <section className="dashboard-section" id="method" aria-labelledby="method-title">
      <div className="section-heading">
        <div>
          <span className="section-kicker">HOW THIS WORKS</span>
          <h2 id="method-title">Real data, stated weights, honest limits</h2>
        </div>
        <span className="integration-tag"><Info size={13} aria-hidden="true" /> OPEN DATA</span>
      </div>
      <div className="method-note">
        <p className="method-copy">{data?.method ?? 'Loading the method…'}</p>
        <div className="method-tiles">
          {tiles.map((tile) => (
            <div className="method-tile" key={tile.label}>
              <span>{tile.label}</span>
              <strong>{tile.value}</strong>
              <small>{tile.note}</small>
            </div>
          ))}
        </div>
        <p className="method-limits">
          What it is not: river discharge, reservoir releases, drainage capacity and embankment
          condition are not in this screen, so it reads stress from rainfall and soil moisture only.
          River discharge (GloFAS) is the next step and needs a free Copernicus account. Quiet months
          read low for every city, which is the correct answer; the event replay shows what the index
          does on documented flood days.
        </p>
        <p className="demo-note">{data?.source}</p>
      </div>
    </section>
  )
}

export default MethodNote
