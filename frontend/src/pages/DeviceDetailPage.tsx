import { useEffect, useState } from 'react'
import { useParams, Link, useNavigate } from 'react-router-dom'
import { ArrowLeft, Trash2 } from 'lucide-react'
import { devicesApi } from '../api/resources'
import { monitoringApi } from '../api/monitoring'
import { qrApi } from '../api/phase4'
import { useAuth } from '../auth/AuthContext'
import StatusBadge from '../components/StatusBadge'
import type { Device } from '../types'
import type { DeviceMetric } from '../api/monitoring'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts'

export default function DeviceDetailPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { hasPermission } = useAuth()
  const [device, setDevice] = useState<Device | null>(null)
  const [metrics, setMetrics] = useState<DeviceMetric[]>([])
  const [loading, setLoading] = useState(true)
  const [deleting, setDeleting] = useState(false)

  useEffect(() => {
    if (id) {
      Promise.all([
        devicesApi.get(Number(id)),
        monitoringApi.deviceMetrics(Number(id), 24).catch(() => ({ data: [] })),
      ]).then(([devRes, metRes]) => {
        setDevice(devRes.data)
        setMetrics(metRes.data)
      }).finally(() => setLoading(false))
    }
  }, [id])

  if (loading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
      </div>
    )
  }

  if (!device) {
    return <div className="text-center text-slate-500">Device not found.</div>
  }

  const sections = [
    {
      title: 'Overview',
      fields: [
        ['Asset ID', device.asset_id],
        ['Name', device.name],
        ['Status', <StatusBadge key="s" status={device.status} />],
        ['Department', device.department_name || '—'],
        ['Building', device.building_name || '—'],
        ['Floor', device.floor_name || '—'],
        ['Room', device.room_name || '—'],
      ],
    },
    {
      title: 'Hardware',
      fields: [
        ['Manufacturer', device.manufacturer || '—'],
        ['Model', device.model || '—'],
        ['Serial Number', device.serial_number || '—'],
        ['Condition', device.condition || '—'],
        ['Criticality', device.criticality || '—'],
      ],
    },
    {
      title: 'Network',
      fields: [
        ['IP Address', device.ip_address || '—'],
        ['MAC Address', device.mac_address || '—'],
        ['Hostname', device.hostname || '—'],
        ['Network Segment', device.network_segment || '—'],
        ['Monitoring Protocol', device.monitoring_protocol || '—'],
      ],
    },
    {
      title: 'Monitoring',
      fields: [
        ['Monitoring Enabled', device.monitoring_enabled ? 'Yes' : 'No'],
        ['Interval', device.monitoring_interval ? `${device.monitoring_interval}s` : '—'],
        ['Last Seen', device.last_seen_at ? new Date(device.last_seen_at).toLocaleString() : 'Never'],
      ],
    },
    {
      title: 'Asset Information',
      fields: [
        ['Purchase Date', device.purchase_date || '—'],
        ['Purchase Price', device.purchase_price ? `$${device.purchase_price}` : '—'],
        ['Warranty Start', device.warranty_start || '—'],
        ['Warranty Expiry', device.warranty_expiry || '—'],
        ['Lifecycle', device.lifecycle_status || '—'],
      ],
    },
  ]

  return (
    <div>
      <Link to="/devices" className="mb-4 inline-flex items-center gap-1 text-sm text-blue-600 hover:underline">
        <ArrowLeft size={16} /> Back to Devices
      </Link>

      <div className="mb-6 flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="font-mono text-sm text-slate-500">{device.asset_id}</p>
          <h1 className="text-2xl font-bold text-slate-900">{device.name}</h1>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            onClick={async () => {
              if (!id) return
              const { data } = await qrApi.download(Number(id))
              const url = URL.createObjectURL(data as Blob)
              const a = document.createElement('a')
              a.href = url
              a.download = `${device.asset_id}-qr.png`
              a.click()
              URL.revokeObjectURL(url)
            }}
            className="rounded-lg border px-4 py-2 text-sm hover:bg-slate-50"
          >
            Download QR Code
          </button>
          {hasPermission('devices.delete') && (
            <button
              disabled={deleting}
              onClick={async () => {
                if (!id || !window.confirm(`Remove device "${device.name}" (${device.asset_id})? This retires the asset and removes it from active monitoring.`)) return
                setDeleting(true)
                try {
                  await devicesApi.delete(Number(id))
                  navigate('/devices')
                } catch {
                  alert('Failed to remove device.')
                  setDeleting(false)
                }
              }}
              className="inline-flex items-center gap-2 rounded-lg border border-red-200 px-4 py-2 text-sm text-red-600 hover:bg-red-50 disabled:opacity-50"
            >
              <Trash2 size={16} /> Remove Device
            </button>
          )}
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        {sections.map((section) => (
          <div key={section.title} className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
            <h3 className="mb-4 border-b border-slate-100 pb-2 font-semibold text-slate-800">
              {section.title}
            </h3>
            <dl className="space-y-3">
              {section.fields.map(([label, value]) => (
                <div key={String(label)} className="flex justify-between gap-4">
                  <dt className="text-sm text-slate-500">{label}</dt>
                  <dd className="text-right text-sm font-medium text-slate-800">{value}</dd>
                </div>
              ))}
            </dl>
          </div>
        ))}
      </div>

      {device.monitoring_enabled && metrics.length > 0 && (
        <div className="mt-6 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h3 className="mb-4 font-semibold text-slate-800">Performance (Last 24 Hours)</h3>
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={metrics.map((m) => ({
              time: new Date(m.recorded_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
              cpu: m.cpu_usage,
              ram: m.ram_percent,
              disk: m.disk_percent,
            }))}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="time" tick={{ fontSize: 11 }} />
              <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="cpu" stroke="#2563eb" name="CPU %" dot={false} />
              <Line type="monotone" dataKey="ram" stroke="#0891b2" name="RAM %" dot={false} />
              <Line type="monotone" dataKey="disk" stroke="#ca8a04" name="Disk %" dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}

      {device.description && (
        <div className="mt-6 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h3 className="mb-2 font-semibold text-slate-800">Description</h3>
          <p className="text-sm text-slate-600">{device.description}</p>
        </div>
      )}
    </div>
  )
}
