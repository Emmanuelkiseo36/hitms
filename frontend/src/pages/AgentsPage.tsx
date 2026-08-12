import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Check, X, Key, RefreshCw } from 'lucide-react'
import { monitoringApi } from '../api/monitoring'
import { deviceTypesApi, departmentsApi } from '../api/resources'
import type { MonitoringAgent } from '../api/monitoring'
import type { DeviceType, Department } from '../types'

export default function AgentsPage() {
  const [agents, setAgents] = useState<MonitoringAgent[]>([])
  const [pending, setPending] = useState<MonitoringAgent[]>([])
  const [deviceTypes, setDeviceTypes] = useState<DeviceType[]>([])
  const [departments, setDepartments] = useState<Department[]>([])
  const [token, setToken] = useState('')
  const [loading, setLoading] = useState(true)
  const [approving, setApproving] = useState<number | null>(null)

  const load = () => {
    Promise.all([
      monitoringApi.agents(),
      monitoringApi.agents('PENDING'),
      deviceTypesApi.list(),
      departmentsApi.list(),
    ]).then(([all, pend, types, depts]) => {
      setAgents(all.data.results)
      setPending(pend.data.results)
      setDeviceTypes(types.data.results)
      setDepartments(depts.data.results)
    }).finally(() => setLoading(false))
  }

  useEffect(() => { load() }, [])

  const generateToken = async () => {
    const { data } = await monitoringApi.generateEnrollmentToken('Agent deployment')
    setToken(data.token)
  }

  const approve = async (agent: MonitoringAgent) => {
    setApproving(agent.id)
    const pcType = deviceTypes.find((t) => t.code === 'PC') || deviceTypes[0]
    const itDept = departments.find((d) => d.code === 'IT') || departments[0]
    try {
      await monitoringApi.approveAgent(agent.id, {
        device_type: pcType?.id,
        name: agent.hostname,
        department: itDept?.id,
        monitoring_interval: 60,
      })
      load()
    } finally {
      setApproving(null)
    }
  }

  const reject = async (agent: MonitoringAgent) => {
    await monitoringApi.rejectAgent(agent.id, 'Rejected by administrator')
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
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Monitoring Agents</h1>
          <p className="text-slate-500">Enroll, approve, and manage HITMS agents</p>
        </div>
        <div className="flex gap-2">
          <button onClick={load} className="inline-flex items-center gap-2 rounded-lg border px-4 py-2 text-sm hover:bg-slate-50">
            <RefreshCw size={16} /> Refresh
          </button>
          <button onClick={generateToken} className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700">
            <Key size={16} /> Generate Enrollment Token
          </button>
        </div>
      </div>

      {token && (
        <div className="mb-6 rounded-xl border border-green-200 bg-green-50 p-4">
          <p className="text-sm font-medium text-green-800">Enrollment Token (copy now — shown once):</p>
          <code className="mt-2 block break-all rounded bg-white px-3 py-2 font-mono text-sm">{token}</code>
          <p className="mt-2 text-xs text-green-700">
            Run: <code>python main.py enroll --token {token}</code>
          </p>
        </div>
      )}

      {pending.length > 0 && (
        <div className="mb-8">
          <h2 className="mb-4 text-lg font-semibold text-amber-800">Pending Registration ({pending.length})</h2>
          <div className="space-y-3">
            {pending.map((a) => (
              <div key={a.id} className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-amber-200 bg-amber-50 p-4">
                <div>
                  <p className="font-medium">{a.hostname}</p>
                  <p className="text-sm text-slate-600">{a.os_name} {a.os_version} · {a.ip_address || 'No IP'}</p>
                  <p className="text-xs text-slate-500">RAM: {a.ram_total_mb} MB · CPU: {a.cpu_info}</p>
                </div>
                <div className="flex gap-2">
                  <button
                    onClick={() => approve(a)}
                    disabled={approving === a.id}
                    className="inline-flex items-center gap-1 rounded-lg bg-green-600 px-3 py-2 text-sm text-white hover:bg-green-700 disabled:opacity-50"
                  >
                    <Check size={16} /> Approve
                  </button>
                  <button
                    onClick={() => reject(a)}
                    className="inline-flex items-center gap-1 rounded-lg border border-red-300 px-3 py-2 text-sm text-red-700 hover:bg-red-50"
                  >
                    <X size={16} /> Reject
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="overflow-hidden rounded-xl border bg-white shadow-sm">
        <table className="w-full text-left text-sm">
          <thead className="border-b bg-slate-50">
            <tr>
              <th className="px-6 py-3 font-medium text-slate-600">Hostname</th>
              <th className="px-6 py-3 font-medium text-slate-600">Status</th>
              <th className="px-6 py-3 font-medium text-slate-600">Device</th>
              <th className="px-6 py-3 font-medium text-slate-600">Last Heartbeat</th>
            </tr>
          </thead>
          <tbody className="divide-y">
            {agents.map((a) => (
              <tr key={a.id} className="hover:bg-slate-50">
                <td className="px-6 py-4 font-medium">{a.hostname}</td>
                <td className="px-6 py-4">
                  <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${
                    a.status === 'ACTIVE' ? 'bg-green-100 text-green-700' :
                    a.status === 'PENDING' ? 'bg-amber-100 text-amber-700' :
                    'bg-gray-100 text-gray-600'
                  }`}>{a.status}</span>
                </td>
                <td className="px-6 py-4">
                  {a.device ? (
                    <Link to={`/devices/${a.device}`} className="text-blue-600 hover:underline">
                      {a.device_asset_id}
                    </Link>
                  ) : '—'}
                </td>
                <td className="px-6 py-4 text-slate-500">
                  {a.last_heartbeat_at ? new Date(a.last_heartbeat_at).toLocaleString() : 'Never'}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
