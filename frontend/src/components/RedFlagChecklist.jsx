import { ShieldAlert, CircleCheck } from 'lucide-react'

export default function RedFlagChecklist({ flags }) {
  return (
    <section className="surface checklist-card" id="checklist">
      <div className="checklist-heading">
        <div>
          <span className="eyebrow">Before any payment</span>
          <h2 className="section-heading">Eight questions worth asking</h2>
        </div>
        <span className="checklist-count"><ShieldAlert size={15} /> 8 checks</span>
      </div>
      <p className="checklist-intro">
        This is the complete learning checklist, not a personal score report.
        Your SMS carries the questions that were caught and missed in your call.
      </p>
      <div className="flag-list">
        {flags.map((flag, index) => (
          <div className="flag-item" key={flag.code}>
            <span className="flag-number">{String(index + 1).padStart(2, '0')}</span>
            <div className="flag-copy">
              <strong>{flag.label}</strong>
              <p>{flag.detail}</p>
            </div>
            <CircleCheck className="flag-check" size={18} strokeWidth={1.7} />
          </div>
        ))}
      </div>
      <div className="checklist-footnote">
        <ShieldAlert size={16} />
        <span>Never pay on the strength of a phone conversation. Verify ownership, boundaries and seller authority independently.</span>
      </div>
    </section>
  )
}
