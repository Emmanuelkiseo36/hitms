import { useEffect, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend } from 'recharts'
import { AlertTriangle, Brain, RefreshCw } from 'lucide-react'
import { analyticsApi } from '../api/phase4'
import type { AnalyticsData, MaintenancePrediction, MetricAnomaly } from '../api/phase4'

const STATUS_COLORS: Record<string, string> = {
  ONLINE: '#22c55e', OFFLINE: '#ef4444', WARNING: '#eab308',
  UNKNOWN: '#94a3b8', MAINTENANCE: '#3b82f6', RETIRED: '#64748b',
}

export default function AnalyticsPage() {
  const [data, setData] = useState<AnalyticsData | null>(null)
  const [anomalies, setAnomalies] = useState<MetricAnomaly[]>([])
  const [predictions, setPredictions] = useState<MaintenancePrediction[]>([])
  const [loading, setLoading] = useState(true)
  const [running, setRunning] = useState(false)

  const load = () => {
    setLoading(true)
    Promise.all([
      analyticsApi.dashboard(),
      analyticsApi.anomalies(),
      analyticsApi.predictions(),
    ]).then(([dash, anom, pred]) => {
      setData(dash.data)
      setAnomalies(anom.data)
      setPredictions(pred.data)
    }).finally(() => setLoading(false))
  }

  useEffect(() => { load() }, [])

  const runCycle = async () => {
    setRunning(true)
    try {
      await analyticsApi.runCycle()
      load()
    } finally {
      setRunning(false)
    }
  }

  if (loading || !data) {
    return (
      <div className="flex h-64 items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
      </div>
    )
  }

  const statusData = Object.entries(data.device_status).map(([name, value]) => ({
    name, value, fill: STATUS_COLORS[name] || '#94a3b8',
  }))

  const typeData = data.devices_by_type.map((t) => ({
    name: t.device_type__name,
    count: t.count,
  }))

  return (
    <div>
      <div className="mb-6 flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Analytics</h1>
          <p className="text-slate-500">Trends, anomaly detection, and predictive maintenance</p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={runCycle}
            disabled={running}
            className="inline-flex items-center gap-1 rounded-lg border px-3 py-2 text-sm hover:bg-slate-50 disabled:opacity-50"
          >
            <RefreshCw size={14} /> Run Analysis
          </button>
        </div>
      </div>

      <div className="mb-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-6">
        <div className="rounded-xl border bg-white p-4 shadow-sm">
          <p className="text-sm text-slate-500">Total Devices</p>
          <p className="text-2xl font-bold">{data.total_devices}</p>
        </div>
        <div className="rounded-xl border bg-white p-4 shadow-sm">
          <p className="text-sm text-slate-500">Monitoring</p>
          <p className="text-2xl font-bold">{data.monitoring_enabled}</p>
        </div>
        <div className="rounded-xl border bg-white p-4 shadow-sm">
          <p className="text-sm text-slate-500">Avg CPU</p>
          <p className="text-2xl font-bold">{data.metrics_24h.avg_cpu}%</p>
        </div>
        <div className="rounded-xl border bg-white p-4 shadow-sm">
          <p className="text-sm text-slate-500">Avg RAM</p>
          <p className="text-2xl font-bold">{data.metrics_24h.avg_ram}%</p>
        </div>
        <div className="rounded-xl border bg-orange-50 p-4">
          <p className="text-sm text-orange-600">Open Anomalies</p>
          <p className="text-2xl font-bold text-orange-800">{data.open_anomalies ?? anomalies.length}</p>
        </div>
        <div className="rounded-xl border bg-purple-50 p-4">
          <p className="text-sm text-purple-600">Predictions</p>
          <p className="text-2xl font-bold text-purple-800">{data.active_predictions ?? predictions.length}</p>
        </div>
      </div>

      <div className="mb-8 grid gap-6 lg:grid-cols-2">
        <div className="rounded-xl border bg-white p-6 shadow-sm">
          <h3 className="mb-4 flex items-center gap-2 font-semibold">
            <AlertTriangle size={18} className="text-orange-500" /> Detected Anomalies
          </h3>
          {anomalies.length === 0 ? (
            <p className="text-sm text-slate-500">No anomalies detected. Run analysis after devices report metrics.</p>
          ) : (
            <div className="max-h-64 space-y-2 overflow-y-auto">
              {anomalies.map((a) => (
                <div key={a.id} className="rounded-lg border px-3 py-2 text-sm">
                  <p className="font-medium">{a.asset_id} — {a.metric_type}</p>
                  <p className="text-slate-500">{a.message}</p>
                  <p className="text-xs text-slate-400">Severity: {a.severity} · z={a.deviation_score}</p>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="rounded-xl border bg-white p-6 shadow-sm">
          <h3 className="mb-4 flex items-center gap-2 font-semibold">
            <Brain size={18} className="text-purple-500" /> Maintenance Predictions
          </h3>
          {predictions.length === 0 ? (
            <p className="text-sm text-slate-500">No active predictions yet.</p>
          ) : (
            <div className="space-y-2">
              {predictions.map((p) => (
                <div key={p.id} className="rounded-lg border px-3 py-2 text-sm">
                  <p className="font-medium">{p.asset_id} — {p.predicted_issue.replace('_', ' ')}</p>
                  <p className="text-slate-500">{p.basis}</p>
                  <p className="text-xs text-slate-400">
                    By {p.predicted_date} · {(p.confidence * 100).toFixed(0)}% confidence
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-xl border bg-white p-6 shadow-sm">
          <h3 className="mb-4 font-semibold">Device Status Distribution</h3>
          <ResponsiveContainer width="100%" height={280}>
            <PieChart>
              <Pie data={statusData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={90} label>
                {statusData.map((entry, i) => (
                  <Cell key={i} fill={entry.fill} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="rounded-xl border bg-white p-6 shadow-sm">
          <h3 className="mb-4 font-semibold">Devices by Type</h3>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={typeData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" tick={{ fontSize: 11 }} />
              <YAxis />
              <Tooltip />
              <Bar dataKey="count" fill="#1e40af" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  )
}
