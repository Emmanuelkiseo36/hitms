import { FormEvent, useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { Activity } from 'lucide-react'
import { authApi } from '../api/auth'
import { useTheme } from '../theme/ThemeContext'

export default function ResetPasswordPage() {
  const { theme } = useTheme()
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const [token, setToken] = useState(searchParams.get('token') || '')
  const [password, setPassword] = useState('')
  const [passwordConfirm, setPasswordConfirm] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setError('')

    if (password !== passwordConfirm) {
      setError('Passwords do not match.')
      return
    }

    setLoading(true)
    try {
      await authApi.confirmPasswordReset(token.trim(), password, passwordConfirm)
      navigate('/login', { state: { message: 'Password reset successfully. Please sign in.' } })
    } catch (err: unknown) {
      const data = (err as { response?: { data?: { message?: string } } })?.response?.data
      setError(data?.message || 'Could not reset password. The link may have expired.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div
      className="flex min-h-screen items-center justify-center px-4"
      style={{
        background: `linear-gradient(to bottom right, ${theme.primary_color}, #0f172a, ${theme.secondary_color})`,
      }}
    >
      <div className="w-full max-w-md">
        <div className="mb-8 text-center text-white">
          <div
            className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-2xl"
            style={{ backgroundColor: theme.secondary_color }}
          >
            <Activity size={32} />
          </div>
          <h1 className="text-3xl font-bold">{theme.system_name}</h1>
        </div>

        <form onSubmit={handleSubmit} className="rounded-2xl bg-white p-8 shadow-2xl">
          <h2 className="mb-2 text-xl font-semibold text-slate-800">Reset Password</h2>
          <p className="mb-6 text-sm text-slate-500">Choose a new password for your account.</p>

          {error && (
            <div className="mb-4 rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">
              {error}
            </div>
          )}

          <div className="mb-4">
            <label className="mb-1 block text-sm font-medium text-slate-700">Reset Token</label>
            <input
              type="text"
              value={token}
              onChange={(e) => setToken(e.target.value)}
              className="w-full rounded-lg border border-slate-300 px-4 py-2.5 font-mono text-sm focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
              required
            />
          </div>

          <div className="mb-4">
            <label className="mb-1 block text-sm font-medium text-slate-700">New Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full rounded-lg border border-slate-300 px-4 py-2.5 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
              required
              minLength={10}
            />
            <p className="mt-1 text-xs text-slate-400">Minimum 10 characters</p>
          </div>

          <div className="mb-6">
            <label className="mb-1 block text-sm font-medium text-slate-700">Confirm Password</label>
            <input
              type="password"
              value={passwordConfirm}
              onChange={(e) => setPasswordConfirm(e.target.value)}
              className="w-full rounded-lg border border-slate-300 px-4 py-2.5 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
              required
              minLength={10}
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-lg py-2.5 font-medium text-white transition hover:opacity-90 disabled:opacity-50"
            style={{ backgroundColor: 'var(--hitms-primary, #2563eb)' }}
          >
            {loading ? 'Saving...' : 'Reset Password'}
          </button>

          <p className="mt-4 text-center text-sm text-slate-500">
            <Link to="/forgot-password" className="font-medium text-blue-600 hover:underline">
              Request a new reset link
            </Link>
          </p>
        </form>
      </div>
    </div>
  )
}
