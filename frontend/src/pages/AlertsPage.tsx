import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { alertsApi } from '../api/monitoring'
import type { Alert } from '../api/monitoring'

const severityColors: Record<string, string> = {
  CRITICAL: 'bg-red-100 text-red-800 border-red-200',
  HIGH: 'bg-orange-100 text-orange-800 border-orange-200',
  MEDIUM: 'bg-yellow-100 text-yellow-800 border-yellow-200',
  LOW: 'bg-blue-100 text-blue-800 border-blue-200',
  INFO: 'bg-gray-100 text-gray-700 border-gray-200',
}

export default function AlertsPage() {
  const [alerts, setAlerts] = useState<Alert[]>([])
  const [summary, setSummary] = useState({ active_count: 0, critical: 0, high: 0, medium: 0, low: 0 })
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('')

  const load = () => {
    const params: Record<string, string> = {}
    if (filter) params.status = filter
    Promise.all([
      alertsApi.list(params),
      alertsApi.summary(),
    ]).then(([list, sum]) => {
      setAlerts(list.data.results)
      setSummary(sum.data)
    }).finally(() => setLoading(false))
  }

  useEffect(() => { load() }, [filter])

  const handleAck = async (id: number) => {
    await alertsApi.acknowledge(id)
    load()
  }

  const handleResolve = async (id: number) => {
    await alertsApi.resolve(id, 'Resolved by administrator')
    load()
  }

  if (loading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
      </div>
    )
  }

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-slate-900">Alerts</h1>
        <p className="text-slate-500">Automatic alerts from monitoring rules</p>
      </div>

      <div className="mb-6 grid gap-4 sm:grid-cols-4">
        <div className="rounded-xl border bg-white p-4 shadow-sm">
          <p className="text-sm text-slate-500">Active</p>
          <p className="text-2xl font-bold">{summary.active_count}</p>
        </div>
        <div className="rounded-xl border border-red-200 bg-red-50 p-4">
          <p className="text-sm text-red-600">Critical</p>
          <p className="text-2xl font-bold text-red-800">{summary.critical}</p>
        </div>
        <div className="rounded-xl border border-orange-200 bg-orange-50 p-4">
          <p className="text-sm text-orange-600">High</p>
          <p className="text-2xl font-bold text-orange-800">{summary.high}</p>
        </div>
        <div className="rounded-xl border border-yellow-200 bg-yellow-50 p-4">
          <p className="text-sm text-yellow-600">Medium</p>
          <p className="text-2xl font-bold text-yellow-800">{summary.medium}</p>
        </div>
      </div>

      <div className="mb-4 flex gap-2">
        {['', 'TRIGGERED', 'ACKNOWLEDGED', 'RESOLVED'].map((s) => (
          <button
            key={s || 'all'}
            onClick={() => setFilter(s)}
            className={`rounded-lg px-3 py-1.5 text-sm ${filter === s ? 'bg-blue-600 text-white' : 'bg-slate-100 text-slate-600 hover:bg-slate-200'}`}
          >
            {s || 'All'}
          </button>
        ))}
      </div>

      <div className="space-y-3">
        {alerts.length === 0 ? (
          <div className="rounded-xl border border-dashed py-16 text-center text-slate-500">
            No alerts found.
          </div>
        ) : alerts.map((a) => (
          <div key={a.id} className="rounded-xl border bg-white p-4 shadow-sm">
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <div className="mb-1 flex items-center gap-2">
                  <span className={`rounded-full border px-2 py-0.5 text-xs font-medium ${severityColors[a.severity] || severityColors.INFO}`}>
                    {a.severity}
                  </span>
                  <span className="font-mono text-xs text-slate-400">{a.alert_id}</span>
                  <span className="rounded-full bg-slate-100 px-2 py-0.5 text-xs">{a.status}</span>
                </div>
                <Link to={`/alerts/${a.id}`} className="font-medium text-slate-900 hover:text-blue-600">
                  {a.title}
                </Link>
                <p className="mt-1 text-sm text-slate-600">{a.message}</p>
                <p className="mt-1 text-xs text-slate-400">
                  {a.device_asset_id} · {new Date(a.triggered_at).toLocaleString()}
                  {a.metric_value != null && ` · Value: ${a.metric_value.toFixed(1)}%`}
                </p>
              </div>
              <div className="flex gap-2">
                {a.status === 'TRIGGERED' && (
                  <button onClick={() => handleAck(a.id)} className="rounded-lg border px-3 py-1.5 text-sm hover:bg-slate-50">
                    Acknowledge
                  </button>
                )}
                {['TRIGGERED', 'ACKNOWLEDGED', 'INVESTIGATING'].includes(a.status) && (
                  <button onClick={() => handleResolve(a.id)} className="rounded-lg bg-green-600 px-3 py-1.5 text-sm text-white hover:bg-green-700">
                    Resolve
                  </button>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
