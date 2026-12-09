function QuoteCard({ cities }) {
  return (
    <section className="panel-card quote-card" aria-label="Coverage note">
      <div className="quote-photo" aria-hidden="true" />
      <div className="quote-shade" aria-hidden="true" />
      <div className="quote-copy">
        <span className="quote-kicker">Coverage</span>
        <p>Nine cities, one model, live weather. Ninety days of scored history behind every number.</p>
        <span className="quote-meta">{cities} cities scored on the latest observation</span>
      </div>
    </section>
  )
}

export default QuoteCard
