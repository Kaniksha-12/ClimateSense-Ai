function formatPct(value) {
  return `${Math.round(value * 100)}%`
}

function MethodNote({ resource }) {
  const data = resource.data
  const indexStats = data?.backtest?.index_backtest
  const forest = data?.backtest?.metrics?.random_forest
  const rainAlone = data?.baselines?.rain_7_pct

  const cards = [
    {
      num: '01 /',
      label: 'What goes in',
      title: 'Rain does most of the work. Wet soil makes it worse.',
      body: '7-day rain counts 60%, 30-day rain 25%, today\'s rain 15%. Each one is scored against the same city\'s own record, so a median day scores zero and the wettest day on record scores one. Root-zone soil moisture then scales the result between 55% and 100%, because rain on already wet ground is the version that floods.',
      chips: ['7-day rain 60%', '30-day rain 25%', '1-day rain 15%', 'Soil modulation 45%'],
    },
    {
      num: '02 /',
      label: 'What it got right',
      title: indexStats ? `${indexStats.mean_index_event_days.toFixed(2)} on flood days, ${indexStats.mean_index_ordinary_days.toFixed(2)} on ordinary days.` : '—',
      body: indexStats
        ? `${indexStats.event_days.toLocaleString()} documented flood days and ${(indexStats.scored_days - indexStats.event_days).toLocaleString()} ordinary city days from 2000 to 2023, labels from the India Flood Inventory v3. ${formatPct(indexStats.share_event_days_at_least_0_55)} of the flood days land at MEDIUM or above, against ${formatPct(indexStats.share_ordinary_days_at_least_0_55)} of ordinary days. It leans the right way, and it still flags a lot of days that stayed dry.`
        : 'Loading the backtest…',
      chips: ['India Flood Inventory v3', 'NASA POWER 2000-2023'],
    },
    {
      num: '03 /',
      label: 'What it gets wrong',
      title: forest ? `${forest.roc_auc.toFixed(3)} ROC-AUC on years it never saw, ${forest.pr_auc.toFixed(3)} PR-AUC.` : '—',
      body: forest && rainAlone
        ? `A RandomForest on the same features, trained on 2000 to 2018 and tested on 2019 to 2023: ${forest.roc_auc.toFixed(3)} ROC-AUC and ${forest.pr_auc.toFixed(3)} PR-AUC against a ${formatPct(forest.base_rate)} base rate. Precision at its operating threshold is ${forest.precision_at_operating_threshold.toFixed(2)}, so most of its loud days were false alarms. Seven-day rainfall on its own gets ${rainAlone.roc_auc.toFixed(3)} ROC-AUC and ${rainAlone.pr_auc.toFixed(3)} PR-AUC, which is why the forest is a modest gain over one rain threshold and not magic.`
        : 'Loading the backtest…',
      chips: ['Time-based split', 'Labels from IFD v3'],
    },
  ]

  return (
    <section className="dashboard-section" id="method" aria-labelledby="method-title">
      <div className="ig-section-head">
        <span className="ig-kicker">The honest bit</span>
        <h2 id="method-title" className="ig-headline">How the number gets made, and how often it is wrong.</h2>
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
      <span className="aside-note aside-note--dark">
        24 years of rain went in. the model came out saying "probably not" about 98% of the time. rude, and also correct.
      </span>
      <p className="ig-limits">
        <strong>What this is not.</strong> It does not forecast floods. River discharge is missing,
        and so are reservoir releases, drainage capacity and embankment condition. GloFAS discharge
        is the next thing to add and it needs a free Copernicus account. Delhi and Kolkata have too
        few flood days in the test years to score, so the page prints no number for them.
      </p>
      <p className="ig-source">Sources: NASA POWER daily rainfall and soil moisture, 2000 to 2023. Labels from the India Flood Inventory v3.</p>
    </section>
  )
}

export default MethodNote
