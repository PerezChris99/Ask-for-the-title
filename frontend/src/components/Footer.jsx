import { ArrowUpRight } from 'lucide-react'
import { Link } from 'react-router-dom'

export default function Footer() {
  return (
    <footer className="site-footer">
      <div className="footer-inner">
        <div>
          <div className="brand">
            <span className="brand-mark">AT</span>
            <span><strong>Ask for the Title</strong><small>A plot of land. A plot twist.</small></span>
          </div>
          <p className="footer-copy" style={{ maxWidth: 430, marginTop: 14 }}>
            A voice-first awareness experience about slowing down, asking better questions
            and independently verifying land before any transaction.
          </p>
        </div>
        <nav className="footer-links" aria-label="Legal and contact">
          <Link to="/privacy">Privacy</Link>
          <Link to="/terms">Terms</Link>
          <Link to="/cookies">Cookies</Link>
          <Link to="/contact">Contact <ArrowUpRight size={12} /></Link>
        </nav>
        <div className="footer-copy">© {new Date().getFullYear()} Ask for the Title. Built for awareness, not legal advice.</div>
      </div>
    </footer>
  )
}
