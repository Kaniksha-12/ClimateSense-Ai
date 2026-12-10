function QuoteCard({ cities }) {
  return (
    <section className="panel-card quote-card" aria-label="Coverage note">
      <div className="quote-photo" aria-hidden="true" />
      <div className="quote-shade" aria-hidden="true" />
      <div className="quote-copy">
        <span className="quote-kicker">Coverage</span>
        <p>Nine cities, 24 years of rainfall, one index. Every score on this page comes from the same two open datasets.</p>
        <span className="quote-meta">{cities} cities scored on the latest NASA POWER observation</span>
      </div>
    </section>
  )
}

export default QuoteCard
