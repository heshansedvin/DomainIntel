import { useMemo, useState } from 'react'
import { useAuth } from './auth/AuthContext'
import { Activity, AlertTriangle, ArrowUpRight, BarChart3, Bell, BookOpen, CheckCircle2, ChevronDown, CircleHelp, Clock3, Database, Globe2, KeyRound, LayoutDashboard, LifeBuoy, LockKeyhole, Menu, Network, Plus, Search, Server, Settings, ShieldCheck, SlidersHorizontal, Sparkles, TerminalSquare, X } from 'lucide-react'
import { Area, AreaChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

type NavItem = { label: string; icon: typeof LayoutDashboard }
const navItems: NavItem[] = [
  { label: 'Overview', icon: LayoutDashboard }, { label: 'Domain Intelligence', icon: Globe2 }, { label: 'DNS Intelligence', icon: Network },
  { label: 'WHOIS Intelligence', icon: Database }, { label: 'SSL / TLS', icon: LockKeyhole }, { label: 'Certificate Transparency', icon: ShieldCheck },
  { label: 'IP Intelligence', icon: Server }, { label: 'Reports', icon: BarChart3 },
]
const chartData = [{ name: 'Mon', lookups: 68 }, { name: 'Tue', lookups: 84 }, { name: 'Wed', lookups: 62 }, { name: 'Thu', lookups: 116 }, { name: 'Fri', lookups: 98 }, { name: 'Sat', lookups: 136 }, { name: 'Sun', lookups: 151 }]
const recentSearches = [{ domain: 'example.com', type: 'Domain intelligence', time: '2 min ago', status: 'Complete' }, { domain: 'cloudflare.com', type: 'DNS intelligence', time: '18 min ago', status: 'Complete' }, { domain: 'stripe.com', type: 'SSL / TLS', time: '1 hr ago', status: 'Complete' }, { domain: 'openai.com', type: 'Domain intelligence', time: '3 hrs ago', status: 'Complete' }]

function App() {
  const { user, logout } = useAuth()
  const [active, setActive] = useState('Overview')
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [query, setQuery] = useState('')
  const [lastSearch, setLastSearch] = useState('')
  const [notice, setNotice] = useState('')
  const pageTitle = active === 'Overview' ? 'Overview' : active
  const filteredSearches = useMemo(() => recentSearches.filter(item => item.domain.includes(query.toLowerCase())), [query])
  const [loading, setLoading] = useState(false)
  const runSearch = async () => {
    const clean = query.trim().toLowerCase().replace(/^https?:\/\//, '').split('/')[0]
    if (!clean) { setNotice('Enter a domain to begin a passive lookup.'); return }
    setLoading(true); setNotice('Validating domain and contacting the intelligence API…')
    try {
      const response = await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/api/v1/investigations`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ domain: clean }) })
      const payload = await response.json()
      if (!response.ok) throw new Error(payload.detail?.[0]?.msg || payload.detail || 'The API rejected this domain.')
      setLastSearch(payload.domain); setNotice(`Investigation queued for ${payload.domain} · passive collection only`)
    } catch (error) { setNotice(error instanceof Error ? error.message : 'Unable to reach the intelligence API.') }
    finally { setLoading(false) }
  }
  const exportCsv = () => { const csv = 'Domain,Module,Time,Status\n' + recentSearches.map(x => `${x.domain},${x.type},${x.time},${x.status}`).join('\n'); const blob = new Blob([csv], { type: 'text/csv' }); const url = URL.createObjectURL(blob); const a = document.createElement('a'); a.href = url; a.download = 'domainintel-searches.csv'; a.click(); URL.revokeObjectURL(url); setNotice('CSV report exported successfully.') }

  return <div className="app-shell">
    <aside className={`sidebar ${sidebarOpen ? 'open' : ''}`}>
      <div className="brand"><div className="brand-mark"><Activity size={19} /></div><div><strong>Domain<span>Intel</span></strong><small>INTELLIGENCE CONSOLE</small></div><button className="icon-button mobile-close" onClick={() => setSidebarOpen(false)}><X size={18} /></button></div>
      <div className="workspace"><div className="workspace-avatar">AC</div><div><b>Acme Security</b><small>Research workspace</small></div><ChevronDown size={15} /></div>
      <div className="nav-label">WORKSPACE</div><nav>{navItems.map(({ label, icon: Icon }) => <button className={`nav-item ${active === label ? 'active' : ''}`} key={label} onClick={() => { setActive(label); setSidebarOpen(false) }}><Icon size={17} /><span>{label}</span>{label === 'Reports' && <span className="new-pill">NEW</span>}</button>)}</nav>
      <div className="sidebar-bottom"><div className="nav-label">SYSTEM</div><button className="nav-item"><Settings size={17} />Settings</button><button className="nav-item"><CircleHelp size={17} />Documentation</button><div className="system-status"><span className="status-dot" />All systems operational</div></div>
    </aside>
    <main className="main-content">
      <header className="topbar"><button className="icon-button menu-button" onClick={() => setSidebarOpen(true)}><Menu size={20} /></button><div className="breadcrumbs"><span>Workspace</span><span>/</span><b>{pageTitle}</b></div><div className="top-actions"><button className="icon-button" aria-label="Notifications"><Bell size={18} /><i /></button><div className="top-avatar">{user?.avatar_url ? <img src={user.avatar_url} alt="" /> : (user?.username?.slice(0, 2).toUpperCase() || 'DI')}</div><span className="text-xs text-slate-300">{user?.username}</span><button className="icon-button" onClick={logout} aria-label="Log out" title="Log out"><KeyRound size={16} /></button><ChevronDown size={15} /></div></header>
      <div className="content-wrap"><div className="page-heading"><div><div className="eyebrow"><span className="pulse" />PASSIVE RECONNAISSANCE</div><h1>{pageTitle}</h1><p>Monitor and investigate your external attack surface.</p></div><button className="button secondary" onClick={() => setNotice('Documentation is available from the sidebar.') }><BookOpen size={16} />Documentation</button></div>
        {notice && <div className="notice"><CheckCircle2 size={17} /><span>{notice}</span><button onClick={() => setNotice('')}><X size={15} /></button></div>}
        <section className="search-panel"><div className="search-copy"><div className="search-icon"><Search size={21} /></div><div><h2>Start a new investigation</h2><p>Enter a domain to collect publicly available intelligence.</p></div></div><div className="search-row"><div className="input-wrap"><Globe2 size={17} /><input value={query} onChange={e => setQuery(e.target.value)} onKeyDown={e => e.key === 'Enter' && runSearch()} placeholder="e.g. example.com" aria-label="Domain"/><span>.com</span></div><button className="button primary" onClick={runSearch} disabled={loading}>{loading ? <><Activity size={16} />Connecting…</> : <><Sparkles size={16} />Analyze domain</>}</button></div>{lastSearch && <div className="search-result"><span>Last queued domain</span><b>{lastSearch}</b><span className="result-tag"><CheckCircle2 size={13} /> Ready</span></div>}</section>
        <div className="stats-grid"><StatCard icon={Globe2} label="Domains analyzed" value="1,284" delta="12.5%" detail="vs. last 30 days" /><StatCard icon={Network} label="DNS records collected" value="8,649" delta="8.2%" detail="vs. last 30 days" /><StatCard icon={ShieldCheck} label="Certificates observed" value="3,712" delta="18.7%" detail="vs. last 30 days" /><StatCard icon={AlertTriangle} label="Expiring soon" value="24" delta="Needs attention" detail="within 30 days" warning /></div>
        <div className="dashboard-grid"><section className="panel activity-panel"><div className="panel-heading"><div><h2>Lookup activity</h2><p>Investigations across your workspace</p></div><button className="select-button">Last 7 days <ChevronDown size={14} /></button></div><div className="chart-legend"><span><i className="legend-green" />Lookups</span><b>696 <em>+14.8%</em></b></div><div className="chart"><ResponsiveContainer width="100%" height="100%"><AreaChart data={chartData}><defs><linearGradient id="fillGreen" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#a4f23a" stopOpacity={0.28}/><stop offset="100%" stopColor="#a4f23a" stopOpacity={0}/></linearGradient></defs><XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fill: '#75849a', fontSize: 11 }} /><YAxis hide domain={[0, 180]} /><Tooltip contentStyle={{ background: '#172235', border: '1px solid #2b3b53', borderRadius: 8, color: '#f2f6fb' }} /><Area type="monotone" dataKey="lookups" stroke="#a4f23a" strokeWidth={2.5} fill="url(#fillGreen)" /></AreaChart></ResponsiveContainer></div></section><section className="panel dns-panel"><div className="panel-heading"><div><h2>DNS record distribution</h2><p>Records collected this month</p></div><button className="more-button">•••</button></div><div className="donut-wrap"><div className="donut"><div><strong>8,649</strong><span>Total records</span></div></div><div className="dns-legend"><Legend label="A / AAAA" value="4,210" color="#a4f23a" /><Legend label="MX" value="1,862" color="#55c6b5" /><Legend label="NS" value="1,404" color="#7292e9" /><Legend label="Other" value="1,173" color="#536277" /></div></div></section></div>
        <section className="panel recent-panel"><div className="panel-heading"><div><h2>Recent investigations</h2><p>Your latest domain intelligence activity</p></div><button className="button ghost" onClick={exportCsv}>View all <ArrowUpRight size={15} /></button></div><div className="table-wrap"><table><thead><tr><th>DOMAIN</th><th>MODULE</th><th>TIME</th><th>STATUS</th><th /></tr></thead><tbody>{filteredSearches.map(item => <tr key={item.domain}><td><span className="domain-icon"><Globe2 size={14} /></span><b>{item.domain}</b></td><td>{item.type}</td><td><Clock3 size={14} />{item.time}</td><td><span className="complete"><CheckCircle2 size={13} />{item.status}</span></td><td><button className="row-action" onClick={() => { setQuery(item.domain); setNotice(`Loaded ${item.domain} into the investigation field.`) }}>Open <ArrowUpRight size={13} /></button></td></tr>)}</tbody></table></div></section>
        <footer><span><LockKeyhole size={13} /> Data collection is passive and limited to publicly available sources.</span><span>DomainIntel v0.1.0 <span className="footer-dot" /> <a href="#status">System status</a></span></footer>
      </div>
    </main>
  </div>
}
function StatCard({ icon: Icon, label, value, delta, detail, warning = false }: { icon: typeof Globe2; label: string; value: string; delta: string; detail: string; warning?: boolean }) { return <div className="stat-card"><div className={`stat-icon ${warning ? 'warning' : ''}`}><Icon size={18} /></div><span className="stat-label">{label}</span><strong className="stat-value">{value}</strong><div className={`stat-delta ${warning ? 'warning-text' : ''}`}><ArrowUpRight size={13} />{delta}<span>{detail}</span></div></div> }
function Legend({ label, value, color }: { label: string; value: string; color: string }) { return <div className="legend-row"><span><i style={{ background: color }} />{label}</span><b>{value}</b></div> }
export default App
