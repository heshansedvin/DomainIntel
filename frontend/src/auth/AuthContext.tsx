import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'
export type User = { id: number; username: string; email?: string; avatar_url?: string }
type Auth = { user: User | null; loading: boolean; error: string | null; login: (email?: string, password?: string) => Promise<void>; register: (username: string, email: string, password: string) => Promise<void>; logout: () => Promise<void> }
const Context = createContext<Auth | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null), [loading, setLoading] = useState(true), [error, setError] = useState<string | null>(null)
  useEffect(() => { fetch(`${API}/api/v1/auth/me`, { credentials: 'include' }).then(async r => { if (r.ok) return setUser(await r.json()); if (r.status !== 401) throw new Error('Authentication service returned an unexpected response.') }).catch(() => setError('Unable to reach the authentication service. Please make sure the DomainIntel API is running.')).finally(() => setLoading(false)) }, [])
  const login = async (email?: string, password?: string) => { if (!email || !password) { setError('Enter your email and password.'); return }; setLoading(true); setError(null); try { const r = await fetch(`${API}/api/v1/auth/login`, { method: 'POST', credentials: 'include', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email, password }) }); const data = await r.json(); if (!r.ok) throw new Error(data.detail || 'Sign in failed.'); setUser(data) } catch (cause) { setError(cause instanceof Error ? cause.message : 'Unable to sign in.') } finally { setLoading(false) } }
  const register = async (username: string, email: string, password: string) => { setLoading(true); setError(null); try { const r = await fetch(`${API}/api/v1/auth/register`, { method: 'POST', credentials: 'include', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ username, email, password }) }); const data = await r.json(); if (!r.ok) throw new Error(data.detail || 'Registration failed.'); setUser(data) } catch (cause) { setError(cause instanceof Error ? cause.message : 'Unable to register.') } finally { setLoading(false) } }
  const logout = async () => { await fetch(`${API}/api/v1/auth/logout`, { method: 'POST', credentials: 'include' }); setUser(null) }
  return <Context.Provider value={{ user, loading, error, login, register, logout }}>{children}</Context.Provider>
}
export function useAuth() { const value = useContext(Context); if (!value) throw new Error('useAuth must be used inside AuthProvider'); return value }
