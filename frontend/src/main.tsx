import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './styles.css'
import App from './App'
import { AuthProvider, useAuth } from './auth/AuthContext'
import { LoginPage } from './auth/LoginPage'

function ProtectedApp() {
  const { user, loading } = useAuth()
  if (loading) return <main className="min-h-screen bg-[#07111f] text-slate-300 grid place-items-center">Loading secure workspace…</main>
  return user ? <App /> : <LoginPage />
}

createRoot(document.getElementById('root')!).render(<StrictMode><AuthProvider><ProtectedApp /></AuthProvider></StrictMode>)
