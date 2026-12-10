import { AlertCircle, Loader2, LockKeyhole, Radar, ShieldCheck, Sparkles } from 'lucide-react'
import { useAuth } from './AuthContext'

function GitHubMark() { return <svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M12 .5a12 12 0 0 0-3.79 23.39c.6.11.82-.26.82-.58v-2.04c-3.34.73-4.04-1.61-4.04-1.61-.55-1.39-1.34-1.76-1.34-1.76-1.09-.75.08-.74.08-.74 1.2.09 1.84 1.23 1.84 1.23 1.07 1.83 2.8 1.3 3.48.99.11-.77.42-1.3.76-1.6-2.67-.3-5.47-1.34-5.47-5.95 0-1.31.47-2.38 1.23-3.22-.12-.3-.53-1.52.12-3.18 0 0 1-.32 3.3 1.23a11.5 11.5 0 0 1 6 0c2.3-1.55 3.3-1.23 3.3-1.23.65 1.66.24 2.88.12 3.18.76.84 1.23 1.91 1.23 3.22 0 4.62-2.81 5.65-5.48 5.95.43.37.81 1.1.81 2.22v3.29c0 .32.22.69.83.57A12 12 0 0 0 12 .5Z" /></svg> }

export function LoginPage() {
  const { login, loading, error } = useAuth()

  return (
    <main className="login-page">
      <div className="login-grid" />
      <div className="login-orb login-orb-left" />
      <div className="login-orb login-orb-right" />
      <div className="login-content">
        <header className="login-brand"><div className="brand-icon"><Radar size={21} strokeWidth={1.8} /></div><div><div className="brand-name">DOMAIN<span>INTEL</span></div><div className="brand-subtitle">SURFACE INTELLIGENCE</div></div></header>
        <section className="login-card">
          <div className="card-topline"><div className="security-icon"><ShieldCheck size={25} strokeWidth={2} /></div><span className="access-badge"><Sparkles size={12} /> Secure access</span></div>
          <div className="login-copy"><p className="eyebrow">PRIVATE INTELLIGENCE WORKSPACE</p><h1>Welcome to DomainIntel</h1><p>Your domain intelligence workspace starts here.</p></div>
          {error && <div role="alert" className="login-error"><AlertCircle size={17} /><span>{error}</span></div>}
          <button type="button" onClick={login} disabled={loading} className="github-button">{loading ? <Loader2 className="spin" size={19} /> : <GitHubMark /> }{loading ? 'Connecting securely…' : 'Continue with GitHub'}</button>
          <div className="trust-line"><LockKeyhole size={14} /> <span>OAuth 2.0</span><i /> <span>Protected workspace</span></div>
        </section>
        <footer className="login-footer"><span>Privacy first</span><i /> <span>Your data stays yours</span></footer>
      </div>
    </main>
  )
}
