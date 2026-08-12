import { FormEvent, useState } from 'react'
import { Link } from 'react-router-dom'
import { Activity } from 'lucide-react'
import { authApi } from '../api/auth'
import { useTheme } from '../theme/ThemeContext'

export default function ForgotPasswordPage() {
  const { theme } = useTheme()
  const [identifier, setIdentifier] = useState('')
  const [message, setMessage] = useState('')
  const [resetToken, setResetToken] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setError('')
    setMessage('')
    setResetToken('')
    setLoading(true)
    try {
      const { data } = await authApi.requestPasswordReset(identifier.trim())
      setMessage(data.message)
      if (data.reset_token) {
        setResetToken(data.reset_token)
      }
    } catch {
      setError('Could not process password reset request. Please try again.')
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
          <h2 className="mb-2 text-xl font-semibold text-slate-800">Forgot Password</h2>
          <p className="mb-6 text-sm text-slate-500">
            Enter your username or email to generate a password reset link.
          </p>

          {message && (
            <div className="mb-4 rounded-lg bg-green-50 px-4 py-3 text-sm text-green-700">
              {message}
            </div>
          )}

          {resetToken && (
            <div className="mb-4 rounded-lg border border-blue-200 bg-blue-50 px-4 py-3 text-sm text-blue-900">
              <p className="mb-2 font-medium">Your reset link (valid for 60 minutes):</p>
              <Link
                to={`/reset-password?token=${encodeURIComponent(resetToken)}`}
                className="break-all font-medium text-blue-700 hover:underline"
              >
                Reset password now
              </Link>
            </div>
          )}

          {error && (
            <div className="mb-4 rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">
              {error}
            </div>
          )}

          <div className="mb-6">
            <label className="mb-1 block text-sm font-medium text-slate-700">Username or Email</label>
            <input
              type="text"
              value={identifier}
              onChange={(e) => setIdentifier(e.target.value)}
              className="w-full rounded-lg border border-slate-300 px-4 py-2.5 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
              required
              autoFocus
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-lg py-2.5 font-medium text-white transition hover:opacity-90 disabled:opacity-50"
            style={{ backgroundColor: 'var(--hitms-primary, #2563eb)' }}
          >
            {loading ? 'Processing...' : 'Generate Reset Link'}
          </button>

          <p className="mt-4 text-center text-sm text-slate-500">
            Remember your password?{' '}
            <Link to="/login" className="font-medium text-blue-600 hover:underline">
              Sign in
            </Link>
          </p>
        </form>
      </div>
    </div>
  )
}
