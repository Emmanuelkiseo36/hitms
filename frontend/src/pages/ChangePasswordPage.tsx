import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { authApi } from '../api/auth'
import { useAuth } from '../auth/AuthContext'

export default function ChangePasswordPage() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [current, setCurrent] = useState('')
  const [next, setNext] = useState('')
  const [confirm, setConfirm] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    if (next.length < 10) {
      setError('New password must be at least 10 characters.')
      return
    }
    if (next !== confirm) {
      setError('Passwords do not match.')
      return
    }
    setLoading(true)
    try {
      await authApi.changePassword(current, next)
      await logout()
      navigate('/login', { state: { message: 'Password changed. Please sign in again.' } })
    } catch {
      setError('Could not change password. Check your current password.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-100 px-4">
      <div className="w-full max-w-md rounded-xl border bg-white p-8 shadow-sm">
        <h1 className="mb-2 text-xl font-bold text-slate-900">Change Password</h1>
        <p className="mb-6 text-sm text-slate-500">
          {user?.username}, you must set a new password before continuing.
        </p>
        <form onSubmit={submit} className="space-y-4">
          <label className="block">
            <span className="text-sm text-slate-600">Current password</span>
            <input
              type="password"
              className="mt-1 w-full rounded-lg border px-3 py-2"
              value={current}
              onChange={(e) => setCurrent(e.target.value)}
              required
            />
          </label>
          <label className="block">
            <span className="text-sm text-slate-600">New password</span>
            <input
              type="password"
              className="mt-1 w-full rounded-lg border px-3 py-2"
              value={next}
              onChange={(e) => setNext(e.target.value)}
              required
            />
          </label>
          <label className="block">
            <span className="text-sm text-slate-600">Confirm new password</span>
            <input
              type="password"
              className="mt-1 w-full rounded-lg border px-3 py-2"
              value={confirm}
              onChange={(e) => setConfirm(e.target.value)}
              required
            />
          </label>
          {error && <p className="text-sm text-red-600">{error}</p>}
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-lg bg-blue-600 py-2 text-white hover:bg-blue-700 disabled:opacity-50"
          >
            {loading ? 'Saving...' : 'Update Password'}
          </button>
        </form>
      </div>
    </div>
  )
}
