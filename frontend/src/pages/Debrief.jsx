import { useState } from 'react'
import { ArrowRight, Check, Copy, ExternalLink, PhoneCall, Share2 } from 'lucide-react'
import { Link } from 'react-router-dom'
import EndingCard from '../components/EndingCard.jsx'
import ParallaxHero from '../components/ParallaxHero.jsx'
import RedFlagChecklist from '../components/RedFlagChecklist.jsx'
import { useDebrief } from '../hooks/useDebrief.js'

function SharePanel({ endingCode }) {
  const [copied, setCopied] = useState(false)
  const shareUrl = window.location.href
  const shareText = `I tried Ask for the Title — a phone-based exercise about spotting land-fraud warning signs. My outcome: ${endingCode}. Ask for the title first.`

  async function share() {
    try {
      if (navigator.share) {
        await navigator.share({ title: 'Ask for the Title', text: shareText, url: shareUrl })
        return
      }
      await navigator.clipboard.writeText(`${shareText} ${shareUrl}`)
      setCopied(true)
      window.setTimeout(() => setCopied(false), 2200)
    } catch {
      setCopied(false)
    }
  }

  return (
    <div className="share-panel">
      <div className="share-icon"><Share2 size={19} /></div>
      <div className="share-copy">
        <strong>Pass the questions on.</strong>
        <p>Share the learning checklist with someone who is viewing land.</p>
      </div>
      <button type="button" className="btn btn-secondary" onClick={share}>
        {copied ? <Check size={15} /> : <Copy size={15} />}
        {copied ? 'Copied' : 'Share checklist'}
      </button>
    </div>
  )
}

export default function Debrief() {
  const { endingCode, ending, flags } = useDebrief()
  return (
    <div className="debrief-page">
      <ParallaxHero />
      <section className="journey-strip" id="how-it-works">
        <div className="journey-step"><span>01</span><strong>Call</strong><small>Meet The Broker</small></div>
        <div className="journey-line" />
        <div className="journey-step"><span>02</span><strong>Question</strong><small>Ask before you agree</small></div>
        <div className="journey-line" />
        <div className="journey-step"><span>03</span><strong>Debrief</strong><small>See what you caught</small></div>
        <div className="journey-line" />
        <div className="journey-step"><span>04</span><strong>Remember</strong><small>Keep the checklist</small></div>
      </section>

      <section className="debrief-heading">
        <span className="eyebrow">The conversation is over</span>
        <h2 className="page-title">Here is what to remember.</h2>
        <p className="page-subtitle">
          {ending.summary} The scenario is fictional; the questions are practical.
          This page explains the outcome code carried in your SMS link.
        </p>
      </section>

      <div className="debrief-grid">
        <div className="debrief-primary">
          <EndingCard endingCode={endingCode} />
          <SharePanel endingCode={endingCode} />
        </div>
        <RedFlagChecklist flags={flags} />
      </div>

      <section className="last-word">
        <div className="last-word-icon"><PhoneCall size={20} /></div>
        <div>
          <span className="eyebrow">Take this into the next viewing</span>
          <h2>Ask for the title first.</h2>
          <p>Then the survey. Then the seller’s ID. Verify independently before making a commitment or payment.</p>
        </div>
        <Link to="/endings" className="text-link">How the outcomes work <ArrowRight size={15} /></Link>
      </section>

      <div className="disclaimer-line">
        <ExternalLink size={14} />
        <span>Ask for the Title is an educational role-play. It does not authenticate land documents, identify fraud in a real transaction or replace legal and land-survey professionals.</span>
      </div>
    </div>
  )
}
