import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Plus, Search, Trash2 } from 'lucide-react'
import { devicesApi } from '../api/resources'
import { useAuth } from '../auth/AuthContext'
import StatusBadge from '../components/StatusBadge'
import type { Device } from '../types'

export default function DevicesPage() {
  const { hasPermission } = useAuth()
  const canDelete = hasPermission('devices.delete')
  const [devices, setDevices] = useState<Device[]>([])
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [deletingId, setDeletingId] = useState<number | null>(null)

  const loadDevices = () => {
    setLoading(true)
    const params: Record<string, string> = {}
    if (search) params.search = search
    devicesApi.list(params)
      .then(({ data }) => setDevices(data.results))
      .catch(console.error)
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    loadDevices()
  }, [search])

  const removeDevice = async (device: Device) => {
    if (!window.confirm(`Remove device "${device.name}" (${device.asset_id})? This retires the asset and removes it from active monitoring.`)) {
      return
    }
    setDeletingId(device.id)
    try {
      await devicesApi.delete(device.id)
      setDevices((prev) => prev.filter((d) => d.id !== device.id))
    } catch {
      alert('Failed to remove device.')
    } finally {
      setDeletingId(null)
    }
  }

  return (
    <div>
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Devices</h1>
          <p className="text-slate-500">Manage registered IT assets and endpoints</p>
        </div>
        <Link
          to="/devices/register"
          className="inline-flex items-center gap-2 rounded-lg px-4 py-2.5 text-sm font-medium text-white hover:opacity-90"
          style={{ backgroundColor: 'var(--hitms-primary, #2563eb)' }}
        >
          <Plus size={18} />
          Register Device
        </Link>
      </div>

      <div className="mb-4 relative max-w-md">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" size={18} />
        <input
          type="text"
          placeholder="Search by asset ID, name, IP, hostname..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="w-full rounded-lg border border-slate-300 py-2.5 pl-10 pr-4 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
        />
      </div>

      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
        {loading ? (
          <div className="flex h-48 items-center justify-center">
            <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
          </div>
        ) : devices.length === 0 ? (
          <div className="py-16 text-center text-slate-500">
            <p>No devices found.</p>
            <Link to="/devices/register" className="mt-2 inline-block text-blue-600 hover:underline">
              Register a device
            </Link>
          </div>
        ) : (
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 bg-slate-50">
              <tr>
                <th className="px-6 py-3 font-medium text-slate-600">Asset ID</th>
                <th className="px-6 py-3 font-medium text-slate-600">Name</th>
                <th className="px-6 py-3 font-medium text-slate-600">Type</th>
                <th className="px-6 py-3 font-medium text-slate-600">Department</th>
                <th className="px-6 py-3 font-medium text-slate-600">IP Address</th>
                <th className="px-6 py-3 font-medium text-slate-600">Status</th>
                <th className="px-6 py-3 font-medium text-slate-600">Monitoring</th>
                {canDelete && <th className="px-6 py-3 font-medium text-slate-600">Actions</th>}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {devices.map((d) => (
                <tr key={d.id} className="hover:bg-slate-50">
                  <td className="px-6 py-4">
                    <Link to={`/devices/${d.id}`} className="font-medium text-blue-600 hover:underline">
                      {d.asset_id}
                    </Link>
                  </td>
                  <td className="px-6 py-4">{d.name}</td>
                  <td className="px-6 py-4">{d.device_type_name}</td>
                  <td className="px-6 py-4">{d.department_name || '—'}</td>
                  <td className="px-6 py-4 font-mono text-xs">{d.ip_address || '—'}</td>
                  <td className="px-6 py-4"><StatusBadge status={d.status} /></td>
                  <td className="px-6 py-4">
                    {d.monitoring_enabled ? (
                      <span className="text-green-600">Enabled</span>
                    ) : (
                      <span className="text-slate-400">Disabled</span>
                    )}
                  </td>
                  {canDelete && (
                    <td className="px-6 py-4">
                      <button
                        onClick={() => removeDevice(d)}
                        disabled={deletingId === d.id}
                        className="inline-flex items-center gap-1 rounded-lg border border-red-200 px-2 py-1 text-xs text-red-600 hover:bg-red-50 disabled:opacity-50"
                        title="Remove device"
                      >
                        <Trash2 size={14} />
                        Remove
                      </button>
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}
