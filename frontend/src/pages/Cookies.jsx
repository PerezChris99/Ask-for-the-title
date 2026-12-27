import { Cookie, LockKeyhole } from 'lucide-react'

export default function Cookies() {
  return (
    <article className="legal-page">
      <span className="eyebrow">Legal · Cookies</span>
      <h1 className="page-title">Small, purposeful browser storage.</h1>
      <p className="legal-updated">Effective date: 28 December 2026</p>
      <section><h2><LockKeyhole size={18} /> Administrator session cookie</h2><p>The private dashboard uses a signed JWT session in an HttpOnly cookie named <code>asktitle_session</code>. The cookie is scoped to the API path, uses SameSite=Strict and is marked Secure in production. It is necessary to authenticate an administrator. It is not used to track public visitors.</p></section>
      <section><h2><Cookie size={18} /> Public pages</h2><p>The public learning pages do not currently set advertising, analytics or cross-site tracking cookies. The frontend uses the browser’s built-in session, navigation and share capabilities. Your browser may store ordinary network cache files.</p></section>
      <section><h2>Managing cookies</h2><p>You can clear site cookies through your browser settings. Clearing the administrator cookie signs you out. Blocking essential cookies will prevent the administrator dashboard from maintaining its authenticated session. Public learning pages remain available.</p></section>
      <section><h2>Changes</h2><p>This notice will be updated if analytics, optional cookies or other tracking technologies are introduced. Any such addition must be assessed and disclosed before release.</p></section>
    </article>
  )
}
