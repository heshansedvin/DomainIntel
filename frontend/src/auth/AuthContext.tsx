import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'
export type User = { id: number; username: string; email?: string; avatar_url?: string }
type Auth = { user: User | null; loading: boolean; error: string | null; login: () => void; logout: () => Promise<void> }
const Context = createContext<Auth | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null), [loading, setLoading] = useState(true), [error, setError] = useState<string | null>(null)
  useEffect(() => { fetch(`${API}/api/v1/auth/me`, { credentials: 'include' }).then(r => r.ok ? r.json() : null).then(setUser).catch(() => setError('Unable to reach the authentication service')).finally(() => setLoading(false)) }, [])
  const login = () => { setLoading(true); window.location.href = `${API}/api/v1/auth/github/login` }
  const logout = async () => { await fetch(`${API}/api/v1/auth/logout`, { method: 'POST', credentials: 'include' }); setUser(null) }
  return <Context.Provider value={{ user, loading, error, login, logout }}>{children}</Context.Provider>
}
export function useAuth() { const value = useContext(Context); if (!value) throw new Error('useAuth must be used inside AuthProvider'); return value }
