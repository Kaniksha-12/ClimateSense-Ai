import { useEffect } from 'react'

// Scroll-linked behaviour: sections rise into view once, the hero drifts with the page,
// and a thin progress bar tracks how far down the dashboard you are.
export default function useScrollEffects() {
  useEffect(() => {
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    const targets = Array.from(document.querySelectorAll('[data-reveal]'))

    if (reduced) {
      targets.forEach((target) => target.classList.add('is-visible'))
      return undefined
    }

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible')
            observer.unobserve(entry.target)
          }
        })
      },
      { threshold: 0.12, rootMargin: '0px 0px -6% 0px' },
    )
    targets.forEach((target) => observer.observe(target))

    let frame = 0
    const onScroll = () => {
      if (frame) return
      frame = window.requestAnimationFrame(() => {
        const y = window.scrollY
        const max = Math.max(document.documentElement.scrollHeight - window.innerHeight, 1)
        document.documentElement.style.setProperty('--scroll-pct', String(Math.min(100, (y / max) * 100)))
        document.documentElement.style.setProperty('--parallax', Math.min(y * 0.14, 110).toFixed(1) + 'px')
        frame = 0
      })
    }
    window.addEventListener('scroll', onScroll, { passive: true })
    onScroll()

    return () => {
      observer.disconnect()
      window.removeEventListener('scroll', onScroll)
    }
  }, [])
}
