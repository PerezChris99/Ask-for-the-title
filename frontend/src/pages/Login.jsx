import { useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import { LockKeyhole, ShieldCheck } from 'lucide-react'
import { useAuthStore } from '../store/useAuthStore.js'

export default function Login() {
  const navigate = useNavigate()
  const login = useAuthStore((state) => state.login)
  const loading = useAuthStore((state) => state.loading)
  const error = useAuthStore((state) => state.error)
  const authenticated = useAuthStore((state) => state.isAuthenticated)
  const hydrating = useAuthStore((state) => state.hydrating)
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')

  if (hydrating) return <div className="loading-panel">Checking session…</div>
  if (authenticated) return <Navigate to="/dashboard/calls" replace />

  async function handleSubmit(event) {
    event.preventDefault()
    const success = await login(email.trim(), password)
    if (success) navigate('/dashboard/calls', { replace: true })
  }

  return (
    <div className="login-layout">
      <div className="login-story">
        <span className="eyebrow"><ShieldCheck size={13} /> Private operations</span>
        <h1>Call records stay behind the door.</h1>
        <p>Sign in to review call outcomes, red-flag patterns and the operational dashboard.</p>
        <div className="login-assurance"><LockKeyhole size={17} /><span>JWT session in an HttpOnly, SameSite cookie.</span></div>
      </div>
      <form className="surface login-card" onSubmit={handleSubmit}>
        <div className="login-card-icon"><LockKeyhole size={20} /></div>
        <h2>Administrator sign in</h2>
        <p>Use the administrator credentials configured on the server.</p>
        <label className="field-label" htmlFor="admin-email">Email address</label>
        <input id="admin-email" className="field" type="email" autoComplete="username" required maxLength={254} value={email} onChange={(event) => setEmail(event.target.value)} />
        <label className="field-label" htmlFor="admin-password">Password</label>
        <input id="admin-password" className="field" type="password" autoComplete="current-password" required maxLength={256} value={password} onChange={(event) => setPassword(event.target.value)} />
        {error && <p className="error-text" role="alert">{error}</p>}
        <button className="btn login-submit" type="submit" disabled={loading}>
          {loading ? 'Signing in…' : 'Sign in securely'}
        </button>
        <small className="login-footnote">There is no public registration route.</small>
      </form>
    </div>
  )
}
