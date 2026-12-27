import { ArrowLeft, ArrowRight, BadgeCheck, CircleAlert, Footprints, ShieldAlert, XCircle } from 'lucide-react'
import { Link } from 'react-router-dom'

const endings = [
  {
    code: 'CAUGHT_IT',
    title: 'You caught it',
    trigger: 'Four or more warning signs challenged',
    description: 'You asked enough of the difficult questions to expose several gaps in the Broker’s story.',
    icon: BadgeCheck,
    tone: 'success',
  },
  {
    code: 'HALF_CAUGHT',
    title: 'You caught some',
    trigger: 'Two or three warning signs, after six caller turns',
    description: 'You challenged part of the story. The debrief points out the checks that still needed attention.',
    icon: CircleAlert,
    tone: 'warning',
  },
  {
    code: 'SCAMMED',
    title: 'You were close to paying',
    trigger: 'Zero or one warning sign, and you agree to pay',
    description: 'The role-play shows how a rushed decision can happen before basic verification is complete.',
    icon: XCircle,
    tone: 'danger',
  },
  {
    code: 'WALKED_AWAY',
    title: 'You walked away',
    trigger: 'You end the conversation before deciding',
    description: 'Walking away is a sound option when the information you need is not available.',
    icon: Footprints,
    tone: 'neutral',
  },
]

export default function Endings() {
  return (
    <div className="content-page">
      <div className="page-intro">
        <span className="eyebrow">Four possible outcomes</span>
        <h1 className="page-title">The ending follows your questions.</h1>
        <p className="page-subtitle">
          The score is calculated by deterministic rules from what the caller asks.
          The Broker never sees the score and cannot award himself a pass.
        </p>
      </div>
      <div className="ending-explainer">
        <div className="explainer-icon"><ShieldAlert size={22} /></div>
        <div>
          <strong>Eight checks. One point each.</strong>
          <p>Ask about the title, survey, seller identity, price, urgency, site visit, payment and the owner’s presence.</p>
        </div>
      </div>
      <div className="ending-cards-grid">
        {endings.map(({ code, title, trigger, description, icon: Icon, tone }, index) => (
          <article className={`ending-explainer-card outcome-${tone}`} key={code}>
            <div className="outcome-top"><span>0{index + 1} / 04</span><Icon size={21} /></div>
            <span className="outcome-code">{code}</span>
            <h2>{title}</h2>
            <span className="outcome-trigger">{trigger}</span>
            <p>{description}</p>
          </article>
        ))}
      </div>
      <div className="call-flow-note">
        <div>
          <span className="eyebrow">After the ending locks</span>
          <h2>The Broker steps aside.</h2>
          <p>A separate debrief agent explains what you caught and missed. The caller then receives a red-flag checklist by SMS.</p>
        </div>
        <Link className="btn" to="/debrief">Return to the checklist <ArrowRight size={15} /></Link>
      </div>
      <Link to="/debrief" className="back-link"><ArrowLeft size={15} /> Back to the experience</Link>
    </div>
  )
}
