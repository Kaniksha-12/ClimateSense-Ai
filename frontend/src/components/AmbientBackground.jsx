function AmbientBackground() {
  return (
    <div className="ambient" aria-hidden="true">
      <span className="ambient-blob blob-one" />
      <span className="ambient-blob blob-two" />
      <span className="ambient-blob blob-three" />
      <div className="ambient-grid" />
      <svg className="ambient-waves" viewBox="0 0 1440 420" preserveAspectRatio="none">
        <path d="M0,120 C260,60 520,180 760,120 C1000,60 1240,180 1440,110" />
        <path d="M0,210 C260,150 520,270 760,210 C1000,150 1240,270 1440,200" />
        <path d="M0,300 C260,240 520,360 760,300 C1000,240 1240,360 1440,290" />
      </svg>
    </div>
  )
}

export default AmbientBackground
