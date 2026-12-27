import { useEffect } from 'react'
import { Navigate, NavLink, Route, Routes, useLocation } from 'react-router-dom'
import {
  BookOpenCheck,
  ChartNoAxesCombined,
  Home,
  LogIn,
  LogOut,
  ShieldCheck,
} from 'lucide-react'
import Debrief from './pages/Debrief.jsx'
import Endings from './pages/Endings.jsx'
import CallLog from './pages/CallLog.jsx'
import Privacy from './pages/Privacy.jsx'
import Terms from './pages/Terms.jsx'
import Cookies from './pages/Cookies.jsx'
import Contact from './pages/Contact.jsx'
import Login from './pages/Login.jsx'
import { useAuthStore } from './store/useAuthStore.js'
import Footer from './components/Footer.jsx'

const navItems = [
  { to: '/debrief', label: 'The experience', icon: Home },
  { to: '/endings', label: 'Four outcomes', icon: BookOpenCheck },
  { to: '/privacy', label: 'Privacy', icon: ShieldCheck },
]

function ProtectedRoute({ children }) {
  const authenticated = useAuthStore((state) => state.isAuthenticated)
  const hydrating = useAuthStore((state) => state.hydrating)
  if (hydrating) return <div className="loading-panel" role="status">Checking dashboard session…</div>
  return authenticated ? children : <Navigate to="/login" replace />
}

function Header() {
  const location = useLocation()
  const authenticated = useAuthStore((state) => state.isAuthenticated)
  const logout = useAuthStore((state) => state.logout)
  return (
    <header className="site-header">
      <div className="header-inner">
        <NavLink to="/debrief" className="brand">
          <span className="brand-mark">AT</span>
          <span><strong>Ask for the Title</strong><small>A plot of land. A plot twist.</small></span>
        </NavLink>
        <nav className="desktop-nav" aria-label="Main navigation">
          {navItems.map(({ to, label, icon: Icon }) => (
            <NavLink key={to} to={to} className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
              <Icon size={16} strokeWidth={1.8} /> {label}
            </NavLink>
          ))}
          {authenticated && (
            <NavLink to="/dashboard/calls" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
              <ChartNoAxesCombined size={16} /> Dashboard
            </NavLink>
          )}
          {authenticated ? (
            <button className="nav-link nav-button" type="button" onClick={logout}>
              <LogOut size={16} /> Sign out
            </button>
          ) : (
            <NavLink to="/login" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
              <LogIn size={16} /> Admin
            </NavLink>
          )}
        </nav>
        <span className="header-tag"><span className="status-dot" /> Voice-first learning</span>
      </div>
    </header>
  )
}

function MobileNav() {
  const authenticated = useAuthStore((state) => state.isAuthenticated)
  const logout = useAuthStore((state) => state.logout)
  const items = authenticated
    ? [
        navItems[0],
        { to: '/dashboard/calls', label: 'Dashboard', icon: ChartNoAxesCombined },
        navItems[2],
      ]
    : navItems

  return (
    <nav className={authenticated ? 'mobile-nav mobile-nav-authenticated' : 'mobile-nav'} aria-label="Mobile navigation">
      {items.map(({ to, label, icon: Icon }) => (
        <NavLink key={to} to={to} className={({ isActive }) => isActive ? 'mobile-nav-link active' : 'mobile-nav-link'}>
          <Icon size={19} /><span>{label}</span>
        </NavLink>
      ))}
      {authenticated && (
        <button className="mobile-nav-link mobile-nav-button" type="button" onClick={logout}>
          <LogOut size={19} /><span>Sign out</span>
        </button>
      )}
    </nav>
  )
}

function App() {
  const checkSession = useAuthStore((state) => state.checkSession)
  useEffect(() => { checkSession() }, [checkSession])

  return (
    <div className="app-shell">
      <Header />
      <main className="page-shell">
        <Routes>
          <Route path="/" element={<Navigate to="/debrief" replace />} />
          <Route path="/debrief" element={<Debrief />} />
          <Route path="/endings" element={<Endings />} />
          <Route path="/privacy" element={<Privacy />} />
          <Route path="/terms" element={<Terms />} />
          <Route path="/cookies" element={<Cookies />} />
          <Route path="/contact" element={<Contact />} />
          <Route path="/login" element={<Login />} />
          <Route path="/dashboard/calls" element={<ProtectedRoute><CallLog /></ProtectedRoute>} />
          <Route path="*" element={<Navigate to="/debrief" replace />} />
        </Routes>
      </main>
      <Footer />
      <MobileNav />
    </div>
  )
}

export default App
