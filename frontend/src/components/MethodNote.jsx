function formatPct(value) {
  return `${Math.round(value * 100)}%`
}

function MethodNote({ resource }) {
  const data = resource.data
  const indexStats = data?.backtest?.index_backtest
  const forest = data?.backtest?.metrics?.random_forest

  const cards = [
    {
      num: '01 /',
      label: 'The index',
      title: 'Rain weighted, soil modulated',
      body: data?.method ?? 'Loading the method…',
      chips: ['7-day rain 60%', '30-day rain 25%', '1-day rain 15%', 'Soil modulation 45%'],
    },
    {
      num: '02 /',
      label: 'Checked against real floods',
      title: indexStats ? `${indexStats.mean_index_event_days.toFixed(2)} on flood days, ${indexStats.mean_index_ordinary_days.toFixed(2)} otherwise` : '—',
      body: indexStats
        ? `${indexStats.event_days.toLocaleString()} documented flood days against ${(indexStats.scored_days - indexStats.event_days).toLocaleString()} ordinary city-days, 2000-2023. ${formatPct(indexStats.share_event_days_at_least_0_55)} of flood days land at MEDIUM or above, against ${formatPct(indexStats.share_ordinary_days_at_least_0_55)} of ordinary days.`
        : 'Loading the backtest…',
      chips: ['India Flood Inventory v3', 'NASA POWER 2000-2023'],
    },
    {
      num: '03 /',
      label: 'Trained on documented events',
      title: forest ? `${forest.roc_auc.toFixed(2)} ROC-AUC on the 2019-2023 holdout` : '—',
      body: forest
        ? `A RandomForest on the same features scores PR-AUC ${forest.pr_auc.toFixed(2)} against a ${forest.base_rate.toFixed(3)} base rate, with ${formatPct(forest.recall_at_10pct_false_alarm)} recall at a 10% false-alarm rate. A rainfall-only threshold scores 0.05 PR-AUC on the same holdout.`
        : 'Loading the backtest…',
      chips: ['Time-based split', 'Labels from IFD v3'],
    },
  ]

  return (
    <section className="dashboard-section" id="method" aria-labelledby="method-title">
      <div className="ig-section-head">
        <span className="ig-kicker">How this works</span>
        <h2 id="method-title" className="ig-headline">We score water stress, then check the score against real floods.</h2>
      </div>
      <div className="ig-grid ig-grid--three">
        {cards.map((card) => (
          <article className="ig-card ig-dark-card" key={card.num}>
            <div className="ig-card-top">
              <span className="ig-num">{card.num}</span>
            </div>
            <span className="ig-label">{card.label}</span>
            <h3 className="ig-card-title">{card.title}</h3>
            <p className="ig-card-body">{card.body}</p>
            <div className="ig-chips ig-chips--tags">
              {card.chips.map((chip) => <span key={chip}>{chip}</span>)}
            </div>
          </article>
        ))}
      </div>
      <p className="ig-limits">
        What it is not: river discharge, reservoir releases, drainage capacity and embankment
        condition are not in this screen. River discharge (GloFAS) is the next step and needs a free
        Copernicus account. This is a stress screen on open data, not an official flood forecast.
      </p>
      <p className="ig-source">{data?.source}</p>
    </section>
  )
}

export default MethodNote
