import { AlertCircle, Eye, EyeOff, Loader2, LockKeyhole, Radar, ShieldCheck, Sparkles } from 'lucide-react'
import { useState } from 'react'
import { useAuth } from './AuthContext'

export function LoginPage() {
  const { login, register, loading, error } = useAuth()
  const [mode, setMode] = useState<'login' | 'register'>('login')
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const submit = (event: React.FormEvent) => { event.preventDefault(); if (mode === 'register') void register(username, email, password); else void login(email, password) }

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
          <form onSubmit={submit} className="native-auth-form">
            {mode === 'register' && <label>Username<input required minLength={3} maxLength={40} autoComplete="username" value={username} onChange={e => setUsername(e.target.value)} /></label>}
            <label>Email<input required type="email" autoComplete="email" value={email} onChange={e => setEmail(e.target.value)} /></label>
            <label>Password<div className="password-field"><input required type={showPassword ? 'text' : 'password'} minLength={12} autoComplete={mode === 'register' ? 'new-password' : 'current-password'} value={password} onChange={e => setPassword(e.target.value)} /><button type="button" className="password-visibility" aria-label={showPassword ? 'Hide password' : 'Show password'} onClick={() => setShowPassword(value => !value)}>{showPassword ? <EyeOff size={17} /> : <Eye size={17} />}</button></div></label>
            <button type="submit" disabled={loading} className="github-button">{loading ? <Loader2 className="spin" size={19} /> : <LockKeyhole size={18} />}{mode === 'register' ? 'Create account' : 'Sign in'}</button>
          </form>
          <button type="button" className="auth-mode-toggle" onClick={() => setMode(mode === 'login' ? 'register' : 'login')}>{mode === 'login' ? 'New to DomainIntel? Create an account' : 'Already registered? Sign in'}</button>
          <div className="trust-line"><LockKeyhole size={14} /> <span>Secure session</span><i /> <span>Protected workspace</span></div>
        </section>
        <footer className="login-footer"><span>Privacy first</span><i /> <span>Your data stays yours</span></footer>
      </div>
    </main>
  )
}
