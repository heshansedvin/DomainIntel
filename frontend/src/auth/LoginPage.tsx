import { AlertCircle, GitBranch, Loader2, LockKeyhole, Radar, ShieldCheck, Sparkles } from 'lucide-react'
import { useAuth } from './AuthContext'

export function LoginPage() {
  const { login, loading, error } = useAuth()

  return <main className="relative min-h-screen overflow-hidden bg-[#080f1d] px-5 py-8 text-white sm:px-8">
    <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_50%_8%,rgba(163,230,53,0.12),transparent_32%),radial-gradient(circle_at_10%_90%,rgba(30,64,175,0.16),transparent_34%)]" />
    <div className="pointer-events-none absolute -left-24 top-1/3 h-64 w-64 rounded-full bg-lime-400/5 blur-3xl" />
    <div className="pointer-events-none absolute -right-20 bottom-1/4 h-72 w-72 rounded-full bg-cyan-400/5 blur-3xl" />
    <div className="relative mx-auto flex min-h-[calc(100vh-4rem)] w-full max-w-md flex-col justify-center">
      <header className="mb-8 flex items-center justify-center gap-3"><div className="flex h-11 w-11 items-center justify-center rounded-2xl border border-lime-300/25 bg-lime-300/10 shadow-[0_0_28px_rgba(163,230,53,0.13)]"><Radar className="h-6 w-6 text-lime-300" strokeWidth={1.8} /></div><div><div className="text-lg font-semibold tracking-[0.18em] text-white">DOMAIN<span className="text-lime-300">INTEL</span></div><div className="mt-0.5 text-[10px] font-medium uppercase tracking-[0.28em] text-slate-500">surface intelligence</div></div></header>
      <section className="rounded-[28px] border border-white/[0.1] bg-white/[0.045] p-7 shadow-2xl shadow-black/30 backdrop-blur-2xl sm:p-9">
        <div className="mb-8 flex h-14 w-14 items-center justify-center rounded-2xl bg-lime-300 text-[#101a12] shadow-[0_0_32px_rgba(163,230,53,0.2)]"><ShieldCheck className="h-7 w-7" strokeWidth={2.1} /></div>
        <div className="mb-8"><p className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.2em] text-lime-300"><Sparkles className="h-3.5 w-3.5" /> secure access</p><h1 className="text-3xl font-semibold tracking-tight text-white sm:text-[34px]">Welcome to DomainIntel</h1><p className="mt-3 max-w-sm text-sm leading-6 text-slate-400">Your domain intelligence workspace starts here.</p></div>
        {error && <div role="alert" className="mb-5 flex gap-3 rounded-xl border border-red-400/20 bg-red-400/10 p-3.5 text-sm leading-5 text-red-200"><AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-red-300" /><span>{error}</span></div>}
        <button type="button" onClick={login} disabled={loading} className="group flex w-full items-center justify-center gap-3 rounded-xl bg-lime-300 px-5 py-3.5 text-sm font-semibold text-[#101a12] shadow-[0_8px_28px_rgba(163,230,53,0.16)] transition hover:bg-lime-200 hover:shadow-[0_10px_34px_rgba(163,230,53,0.25)] active:scale-[0.99] disabled:cursor-not-allowed disabled:opacity-60">{loading ? <Loader2 className="h-5 w-5 animate-spin" /> : <GitBranch className="h-5 w-5" />}{loading ? 'Connecting securely…' : 'Continue with GitHub'}</button>
        <div className="mt-7 flex items-center justify-center gap-2 text-[11px] font-medium uppercase tracking-[0.16em] text-slate-500"><LockKeyhole className="h-3.5 w-3.5 text-lime-300/80" /> OAuth 2.0 · Protected workspace</div>
      </section>
      <footer className="mt-7 text-center text-xs text-slate-600">Privacy first <span className="mx-2 text-slate-700">•</span> Your data stays yours</footer>
    </div>
  </main>
}
