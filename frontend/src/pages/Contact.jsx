import { ArrowUpRight, Bug, MessageCircle, ShieldAlert } from 'lucide-react'

export default function Contact() {
  return (
    <div className="contact-page">
      <span className="eyebrow">Contact and feedback</span>
      <h1 className="page-title">Help make the questions clearer.</h1>
      <p className="page-subtitle">Ask for the Title is a hackathon prototype. Feedback about clarity, accessibility and the call experience is welcome.</p>
      <div className="contact-grid">
        <a className="surface contact-card" href="https://github.com/PerezChris99/Ask-for-the-title/issues" target="_blank" rel="noreferrer">
          <span className="contact-icon"><MessageCircle size={21} /></span>
          <h2>General feedback</h2>
          <p>Report an issue or suggest an improvement in the project repository.</p>
          <strong>Open project issues <ArrowUpRight size={15} /></strong>
        </a>
        <div className="surface contact-card">
          <span className="contact-icon blue"><Bug size={21} /></span>
          <h2>Report a bug</h2>
          <p>Include the route, device and browser, steps to reproduce and the approximate time. Remove personal information from logs and screenshots.</p>
          <span className="contact-note">Do not include phone numbers or call transcripts.</span>
        </div>
        <div className="surface contact-card">
          <span className="contact-icon red"><ShieldAlert size={21} /></span>
          <h2>Security or privacy concern</h2>
          <p>Do not disclose exploitable details or another caller’s data in a public issue. A dedicated private disclosure contact must be added before public launch.</p>
          <span className="contact-note">Private reporting contact not yet configured.</span>
        </div>
      </div>
      <p className="contact-disclaimer">This channel is for the software project only. It is not a land-office, legal-aid or emergency service.</p>
    </div>
  )
}
