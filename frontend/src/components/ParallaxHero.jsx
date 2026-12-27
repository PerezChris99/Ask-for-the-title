import { useEffect, useState } from 'react'
import { ArrowDown, ShieldCheck } from 'lucide-react'
import ImageSlideshow from './ImageSlideshow.jsx'

export default function ParallaxHero() {
  const [offset, setOffset] = useState(0)

  useEffect(() => {
    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)')
    if (reduceMotion.matches) return undefined
    let frame = 0
    const onScroll = () => {
      if (frame) return
      frame = window.requestAnimationFrame(() => {
        setOffset(Math.min(window.scrollY * 0.16, 72))
        frame = 0
      })
    }
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => {
      window.removeEventListener('scroll', onScroll)
      if (frame) window.cancelAnimationFrame(frame)
    }
  }, [])

  return (
    <section className="hero-grid">
      <div className="hero-copy" style={{ transform: `translateY(${offset}px)` }}>
        <span className="hero-kicker"><ShieldCheck size={14} /> A voice-first land-fraud awareness experience</span>
        <h1>Before you buy the land, <em>ask for the title.</em></h1>
        <p className="hero-lede">
          A fast-talking broker has a plot in Namugongo. Your job is to slow him down,
          ask the right questions and spot what is missing — before money changes hands.
        </p>
        <div className="hero-actions">
          <a href="#how-it-works" className="btn">Explore the experience <ArrowDown size={16} /></a>
          <span className="hero-meta">Built around a real-world conversation.</span>
        </div>
        <div className="hero-quote">
          <span className="quote-mark">“</span>
          <div>
            <strong>Fifty by a hundred. Five million. Today only.</strong>
            <small>The Broker’s opening pitch</small>
          </div>
        </div>
      </div>
      <ImageSlideshow />
    </section>
  )
}
