import { useEffect, useState } from 'react'

const slides = [
  { src: '/images/kampala-dusk.svg', alt: 'Illustrated Kampala skyline at dusk', label: 'A conversation can change a decision' },
  { src: '/images/plot-land.svg', alt: 'Illustrated plot of land with a for-sale sign', label: 'A plot in Namugongo. Five million. Today only.' },
  { src: '/images/title-deed.svg', alt: 'Illustrated land title document on a desk', label: 'Ask to see the title before you pay' },
  { src: '/images/phone-sms.svg', alt: 'Illustrated phone showing a checklist message', label: 'Take the checklist with you' },
]

export default function ImageSlideshow() {
  const [active, setActive] = useState(0)

  useEffect(() => {
    const media = window.matchMedia('(prefers-reduced-motion: reduce)')
    if (media.matches) return undefined
    const timer = window.setInterval(() => {
      setActive((current) => (current + 1) % slides.length)
    }, 6000)
    return () => window.clearInterval(timer)
  }, [])

  return (
    <div className="hero-visual" aria-label="Project visual story">
      {slides.map((slide, index) => (
        <img
          key={slide.src}
          className={index === active ? 'hero-slide active' : 'hero-slide'}
          src={slide.src}
          alt={slide.alt}
          loading={index === 0 ? 'eager' : 'lazy'}
          aria-hidden={index !== active}
        />
      ))}
      <div className="hero-visual-overlay" />
      <div className="hero-visual-caption">
        <span className="visual-index">0{active + 1} / 04</span>
        <strong>{slides[active].label}</strong>
      </div>
      <div className="hero-dots" aria-label="Choose visual">
        {slides.map((slide, index) => (
          <button
            key={slide.src}
            type="button"
            className={index === active ? 'hero-dot active' : 'hero-dot'}
            aria-label={`Show visual ${index + 1}`}
            aria-pressed={index === active}
            onClick={() => setActive(index)}
          />
        ))}
      </div>
    </div>
  )
}
