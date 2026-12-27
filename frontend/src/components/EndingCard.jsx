import { ArrowRight, CheckCircle2, CircleAlert, Footprints, XCircle } from 'lucide-react'

const details = {
  CAUGHT_IT: {
    title: 'You caught it',
    description: 'Four or more warning signs were challenged.',
    instruction: 'Keep asking for documents and independently verify each detail.',
    icon: CheckCircle2,
    tone: 'success',
  },
  HALF_CAUGHT: {
    title: 'You caught some',
    description: 'You challenged two or three warning signs.',
    instruction: 'Review the checks you missed before making a real decision.',
    icon: CircleAlert,
    tone: 'warning',
  },
  SCAMMED: {
    title: 'You were close to paying',
    description: 'The role-play reached an agreement before enough checks were made.',
    instruction: 'Pause. A promise, price or deadline is not proof of ownership.',
    icon: XCircle,
    tone: 'danger',
  },
  WALKED_AWAY: {
    title: 'You walked away',
    description: 'You chose not to proceed with the conversation.',
    instruction: 'Walking away is a valid decision when verification is not possible.',
    icon: Footprints,
    tone: 'success',
  },
}

export default function EndingCard({ endingCode }) {
  const item = details[endingCode] || details.WALKED_AWAY
  const Icon = item.icon
  return (
    <article className={`ending-card ending-${item.tone}`}>
      <div className="ending-icon"><Icon size={25} strokeWidth={1.7} /></div>
      <span className="eyebrow">Your call outcome</span>
      <h2>{item.title}</h2>
      <p>{item.description}</p>
      <div className="ending-next"><strong>What to take forward</strong><span>{item.instruction}</span></div>
      <a href="#checklist" className="text-link">Review the checklist <ArrowRight size={15} /></a>
    </article>
  )
}
