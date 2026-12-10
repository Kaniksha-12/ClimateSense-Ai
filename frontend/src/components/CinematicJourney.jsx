import { useEffect, useRef, useState } from 'react'
import { ArrowDown, ArrowUpLeft, CloudRain, Droplets, MapPin, Wind } from 'lucide-react'
import { CITIES, INDIA_PATH, INDIA_VIEWBOX } from '../data/indiaMap.js'

const STOPS = ['01 · Delhi', '02 · India', '03 · Mumbai', '04 · Dashboard']

const clamp01 = (v) => (v < 0 ? 0 : v > 1 ? 1 : v)
const seg = (p, a, b) => clamp01((p - a) / (b - a))
const lerp = (a, b, t) => a + (b - a) * t
const ease = (t) => t * t * (3 - 2 * t)
const smooth = (p, a, b) => ease(seg(p, a, b))

function pickCity(items, name) {
  const list = items || []
  return list.find((item) => String(item.location || '').toLowerCase().startsWith(name.toLowerCase())) || null
}

function reading(city) {
  if (!city) return { temp: '—', humidity: '—', wind: '—', rain: '—', score: '—', level: '', condition: 'Connecting' }
  const rain = Number(city.rainfall)
  return {
    temp: Number(city.temperature).toFixed(1),
    humidity: Number(city.humidity).toFixed(0),
    wind: city.wind_speed === undefined || city.wind_speed === null ? '—' : Number(city.wind_speed).toFixed(1),
    rain: rain.toFixed(1),
    score: Number(city.risk_score).toFixed(2),
    level: city.risk_level || '',
    condition: rain > 0 ? 'Rain today' : 'Dry today',
  }
}

function Scene({ city, name, kicker, title, subtitle, variant, aside }) {
  const data = reading(city)
  return (
    <>
      <div className={`journey-photo journey-photo--${variant}`} data-photo aria-hidden="true" />
      <div className="journey-veil" aria-hidden="true" />
      <div className="journey-ui" data-ui>
        <div className="journey-top">
          <span className="sky-location"><MapPin size={14} aria-hidden="true" /> {name}</span>
          <span className="sky-live"><span aria-hidden="true" /> Live weather</span>
        </div>
        <div className="journey-copy">
          <span className="section-kicker">{kicker}</span>
          <h1>{title}</h1>
          <p>{subtitle}</p>
          {aside && (
            <span className="journey-aside">
              <ArrowUpLeft size={16} aria-hidden="true" />
              {aside}
            </span>
          )}
        </div>
        <div className="journey-weather">
          <div className="journey-temp">
            <span className="journey-temp-value">{data.temp}<span>°C</span></span>
            <span className="journey-temp-label">{data.condition}</span>
          </div>
          <div className="journey-chips">
            <span className="sky-chip"><Droplets size={13} aria-hidden="true" /> {data.humidity}% humidity</span>
            <span className="sky-chip"><Wind size={13} aria-hidden="true" /> {data.wind} m/s wind</span>
            <span className="sky-chip"><CloudRain size={13} aria-hidden="true" /> {data.rain} mm rain</span>
            <span className="sky-chip journey-chip-risk">
              Flood risk <strong>{data.score} {data.level}</strong>
            </span>
          </div>
          <span className="journey-note">Data: NASA POWER daily rainfall and soil moisture. This is a screen, not a forecast.</span>
        </div>
      </div>
    </>
  )
}

export default function CinematicJourney({ risks }) {
  const sectionRef = useRef(null)
  const stageRef = useRef(null)
  const delhiRef = useRef(null)
  const mumbaiRef = useRef(null)
  const mapPlaneRef = useRef(null)
  const mapFrameRef = useRef(null)
  const fogRef = useRef(null)
  const railRef = useRef(null)
  const stopRef = useRef(0)
  const [stop, setStop] = useState(0)
  const [reduced, setReduced] = useState(false)

  const items = risks?.data?.items || []
  const delhi = pickCity(items, 'Delhi')
  const mumbai = pickCity(items, 'Mumbai')

  useEffect(() => {
    const query = window.matchMedia('(prefers-reduced-motion: reduce)')
    const sync = () => setReduced(query.matches)
    sync()
    query.addEventListener('change', sync)
    return () => query.removeEventListener('change', sync)
  }, [])

  useEffect(() => {
    if (reduced) return undefined
    const section = sectionRef.current
    const stage = stageRef.current
    if (!section || !stage) return undefined

    let frame = 0
    let targetX = 0
    let targetY = 0

    const measure = () => {
      const frameEl = mapFrameRef.current
      if (!frameEl) return
      const width = frameEl.clientWidth || 1
      const height = frameEl.clientHeight || 1
      const target = CITIES.find((city) => city.name === 'Mumbai') || CITIES[0]
      targetX = width / 2 - (target.x / 1000) * width
      targetY = (height / 2 - (target.y / 1040) * height) * 0.87
    }

    const apply = () => {
      frame = 0
      const total = section.offsetHeight - window.innerHeight
      const top = section.getBoundingClientRect().top
      const p = total > 0 ? clamp01(-top / total) : 0

      const push = smooth(p, 0.0, 0.2)
      const zoomOut = smooth(p, 0.2, 0.38)
      const fly = smooth(p, 0.38, 0.58)
      const fogIn = smooth(p, 0.53, 0.61)
      const fogOut = smooth(p, 0.61, 0.69)
      const land = smooth(p, 0.6, 0.74)
      const flyOut = smooth(p, 0.76, 0.9)
      const drop = smooth(p, 0.93, 1)

      if (delhiRef.current) {
        const photo = delhiRef.current.querySelector('[data-photo]')
        const ui = delhiRef.current.querySelector('[data-ui]')
        if (photo) photo.style.transform = `scale(${lerp(1.04, 1.24, push)})`
        if (ui) {
          ui.style.opacity = String(1 - seg(p, 0.03, 0.16))
          ui.style.transform = `translate3d(0, ${lerp(0, -6, push)}%, 0)`
        }
        delhiRef.current.style.opacity = String(1 - seg(p, 0.22, 0.32))
        delhiRef.current.style.transform = `scale(${lerp(1, 0.5, zoomOut)})`
        delhiRef.current.style.filter = `blur(${lerp(0, 4, zoomOut)}px)`
      }

      if (mumbaiRef.current) {
        const photo = mumbaiRef.current.querySelector('[data-photo]')
        const ui = mumbaiRef.current.querySelector('[data-ui]')
        if (photo) photo.style.transform = `scale(${lerp(1.22, 1.02, land)})`
        if (ui) ui.style.opacity = String(seg(p, 0.62, 0.72))
        mumbaiRef.current.style.opacity = String(land * (1 - flyOut))
        mumbaiRef.current.style.transform = `scale(${lerp(1.16, 1, land) * lerp(1, 0.72, flyOut)})`
        mumbaiRef.current.style.filter = `blur(${lerp(0, 5, flyOut)}px)`
      }

      if (mapPlaneRef.current) {
        let scale = 1
        let tx = 0
        let ty = 0
        if (p < 0.6) {
          scale = lerp(lerp(2.15, 1, zoomOut), 2.5, fly)
          tx = targetX * fly
          ty = targetY * fly
        } else if (p > 0.76) {
          scale = lerp(2.5, 1, flyOut)
          tx = targetX * (1 - flyOut)
          ty = targetY * (1 - flyOut)
        } else {
          scale = 2.5
          tx = targetX
          ty = targetY
        }
        mapPlaneRef.current.style.transform = `translate3d(${tx.toFixed(1)}px, ${ty.toFixed(1)}px, 0) scale(${scale.toFixed(3)})`
        const inView = Math.max(seg(p, 0.21, 0.33) * (1 - seg(p, 0.6, 0.66)), seg(p, 0.78, 0.88))
        mapPlaneRef.current.style.opacity = String(inView)
      }

      if (fogRef.current) {
        fogRef.current.style.opacity = String(fogIn * (1 - fogOut))
        fogRef.current.style.transform = `scale(${lerp(1.15, 1, fogOut)})`
      }

      if (railRef.current) railRef.current.style.transform = `scaleX(${p.toFixed(4)})`

      stage.style.opacity = String(1 - drop * 0.85)

      const next = p < 0.2 ? 0 : p < 0.6 ? 1 : p < 0.78 ? 2 : 3
      if (next !== stopRef.current) {
        stopRef.current = next
        setStop(next)
      }
    }

    const onScroll = () => {
      if (frame) return
      frame = window.requestAnimationFrame(apply)
    }
    const onResize = () => {
      measure()
      onScroll()
    }

    measure()
    apply()
    window.addEventListener('scroll', onScroll, { passive: true })
    window.addEventListener('resize', onResize)
    return () => {
      window.removeEventListener('scroll', onScroll)
      window.removeEventListener('resize', onResize)
      if (frame) window.cancelAnimationFrame(frame)
    }
  }, [reduced])

  return (
    <section
      ref={sectionRef}
      className={`journey${reduced ? ' journey--static' : ''}`}
      aria-label="Scroll journey: Delhi to the India map to Mumbai"
    >
      <div ref={stageRef} className="journey-stage">
        <div className="journey-sky" aria-hidden="true">
          <span className="journey-aurora journey-aurora--one" />
          <span className="journey-aurora journey-aurora--two" />
          <span className="journey-grid" />
        </div>

        <article ref={delhiRef} className="journey-scene journey-scene--delhi">
          <Scene
            city={delhi}
            name="Delhi, NCT of Delhi"
            kicker="What this is"
            title={<>Nine cities, 24 years of rain,<br />one number that stays quiet in December.</>}
            subtitle="Flood stress for nine Indian cities, built from NASA POWER rainfall and soil moisture, checked against 1,151 real flood days. Scroll and it flies across India."
            variant="delhi"
            aside="it is december. the monsoon clocked out in september. nine LOW readings is the right answer, not a bug."
          />
        </article>

        <div className="journey-map" aria-hidden="true">
          <div ref={mapPlaneRef} className="journey-map-plane">
            <div ref={mapFrameRef} className="journey-map-frame">
              <svg viewBox={INDIA_VIEWBOX} className="journey-map-svg" focusable="false">
                <defs>
                  <linearGradient id="indiaFill" x1="0" y1="0" x2="0.55" y2="1">
                    <stop offset="0" stopColor="#125063" />
                    <stop offset="0.55" stopColor="#0c3448" />
                    <stop offset="1" stopColor="#082234" />
                  </linearGradient>
                </defs>
                <path
                  d={INDIA_PATH}
                  fill="url(#indiaFill)"
                  stroke="#49d7e6"
                  strokeOpacity="0.5"
                  strokeWidth="1.6"
                  strokeLinejoin="round"
                />
              </svg>
              {CITIES.map((city) => (
                <span
                  key={city.name}
                  className={`journey-pin${city.name === 'Mumbai' ? ' is-target' : ''}`}
                  style={{ left: `${(city.x / 1000) * 100}%`, top: `${(city.y / 1040) * 100}%` }}
                >
                  <i />
                  {city.name}
                </span>
              ))}
            </div>
          </div>
        </div>

        <article ref={mumbaiRef} className="journey-scene journey-scene--mumbai">
          <Scene
            city={mumbai}
            name="Mumbai, Maharashtra"
            kicker="Same maths, new city"
            title={<>Mumbai, same maths.</>}
            subtitle="Every city on the map goes through the same index and the same 24 years of records."
            variant="mumbai"
          />
        </article>

        <div ref={fogRef} className="journey-fog" aria-hidden="true">
          <span />
          <span />
        </div>

        <div className="journey-hud">
          <span className="journey-stop">{STOPS[stop]}</span>
          <span className="journey-rail"><span ref={railRef} className="journey-rail-fill" /></span>
          <span className="journey-hint"><ArrowDown size={13} aria-hidden="true" /> scroll</span>
        </div>
      </div>
    </section>
  )
}
