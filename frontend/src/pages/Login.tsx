import { useState, type FormEvent, type ReactNode } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Languages, Network, Quote, Search } from 'lucide-react'
import { loginRequest } from '../api'
import { useAuth } from '../auth/AuthContext'
import { Button } from '../components/ui'

export default function Login() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(e: FormEvent) {
    e.preventDefault()
    setError('')
    setBusy(true)
    try {
      const token = await loginRequest(email, password)
      login(token, email)
      navigate('/app')
    } catch (err) {
      setError((err as Error).message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <AuthShell title="Sign in" subtitle="Access your knowledge workspace.">
      <form onSubmit={submit} className="space-y-4">
        <Field label="Email" type="email" value={email} onChange={setEmail} />
        <Field label="Password" type="password" value={password} onChange={setPassword} />
        <AuthError error={error} />
        <Button type="submit" variant="primary" loading={busy} className="w-full">
          {busy ? 'Signing in…' : 'Sign in'}
        </Button>
      </form>
      <p className="mt-5 text-center text-sm text-muted">
        No account?{' '}
        <Link to="/register" className="font-medium text-accent hover:underline">
          Create one
        </Link>
      </p>
    </AuthShell>
  )
}

const FEATURES = [
  { icon: Network, text: 'Knowledge graph of entities & relationships' },
  { icon: Search, text: 'Hybrid retrieval — vector + keyword + graph' },
  { icon: Quote, text: 'Grounded answers with citations' },
  { icon: Languages, text: 'Multilingual — ask in your language' },
]

export function AnyBookBrand() {
  return (
    <div className="flex items-center gap-3.5">
      <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-tr from-cyan-500 via-sky-400 to-indigo-500 shadow-lg shadow-cyan-500/25 ring-1 ring-white/20">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" className="h-6 w-6 text-slate-950">
          <path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1-2.5-2.5Z" fill="currentColor" fillOpacity="0.2" />
          <path d="M6 6h10" />
          <path d="M6 10h10" />
          <path d="M6 14h6" />
        </svg>
      </div>
      <div>
        <div className="font-display text-2xl font-bold tracking-tight text-ink flex items-center gap-2">
          <span>AnyBook</span>
          <span className="rounded-md bg-cyan-500/10 px-1.5 py-0.5 text-[10px] font-bold uppercase tracking-wider text-cyan-400 ring-1 ring-cyan-500/30">AI</span>
        </div>
        <p className="font-mono text-[10px] tracking-widest text-muted uppercase">Knowledge Intelligence</p>
      </div>
    </div>
  )
}

export function AuthShell({
  title,
  subtitle,
  children,
}: {
  title: string
  subtitle?: string
  children: ReactNode
}) {
  return (
    <div className="app-backdrop grid min-h-full lg:grid-cols-2">
      {/* Brand showcase */}
      <div className="relative hidden flex-col justify-between overflow-hidden border-r border-border p-12 lg:flex">
        <div className="grid-dots pointer-events-none absolute inset-0 opacity-50" />
        <div
          className="pointer-events-none absolute inset-0"
          style={{ background: 'radial-gradient(600px 400px at 20% 15%, rgba(34,211,238,0.10), transparent 60%)' }}
        />
        <AnyBookBrand />
        <div className="relative max-w-md space-y-7">
          <h2 className="font-display text-[32px] font-semibold leading-[1.15] tracking-tight text-ink">
            Turn documents into a queryable web of knowledge.
          </h2>
          <ul className="space-y-3.5">
            {FEATURES.map((f) => {
              const Icon = f.icon
              return (
                <li key={f.text} className="flex items-center gap-3 text-sm text-muted">
                  <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-border bg-elevated text-accent">
                    <Icon size={16} />
                  </span>
                  {f.text}
                </li>
              )
            })}
          </ul>
        </div>
        <div className="relative font-mono text-[11px] uppercase tracking-[0.22em] text-faint">
          Data · Insight · Relationships
        </div>
      </div>

      {/* Form */}
      <div className="flex items-center justify-center p-6">
        <div className="w-full max-w-sm rise">
          <div className="mb-8 lg:hidden">
            <AnyBookBrand />
          </div>
          <h1 className="font-display text-[26px] font-semibold tracking-tight text-ink">{title}</h1>
          {subtitle && <p className="mt-1.5 text-sm text-muted">{subtitle}</p>}
          <div className="mt-7">{children}</div>
        </div>
      </div>
    </div>
  )
}

export function Field({
  label,
  type,
  value,
  onChange,
}: {
  label: string
  type: string
  value: string
  onChange: (v: string) => void
}) {
  return (
    <label className="block">
      <span className="mb-1.5 block text-[13px] font-medium text-muted">{label}</span>
      <input
        type={type}
        value={value}
        required
        onChange={(e) => onChange(e.target.value)}
        className="w-full rounded-lg border border-border bg-elevated px-3.5 py-2.5 text-sm text-ink outline-none transition-colors placeholder:text-faint focus:border-[color-mix(in_srgb,var(--color-cyan)_55%,transparent)] focus:ring-2 focus:ring-[rgba(34,211,238,0.14)]"
      />
    </label>
  )
}

export function AuthError({ error }: { error: string }) {
  if (!error) return null
  return (
    <p className="rounded-lg border border-[rgba(251,113,133,0.28)] bg-[rgba(251,113,133,0.08)] px-3 py-2 text-sm text-bad">
      {error}
    </p>
  )
}
