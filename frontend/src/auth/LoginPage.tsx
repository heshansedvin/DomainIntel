import { AlertCircle, Github, Loader2, LockKeyhole, Radar, ShieldCheck, Sparkles } from 'lucide-react'
import { useAuth } from './AuthContext'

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
          <button type="button" onClick={login} disabled={loading} className="github-button">{loading ? <Loader2 className="spin" size={19} /> : <Github size={20} />}{loading ? 'Connecting securely…' : 'Continue with GitHub'}</button>
          <div className="trust-line"><LockKeyhole size={14} /> <span>OAuth 2.0</span><i /> <span>Protected workspace</span></div>
        </section>
        <footer className="login-footer"><span>Privacy first</span><i /> <span>Your data stays yours</span></footer>
      </div>
    </main>
  )
}
