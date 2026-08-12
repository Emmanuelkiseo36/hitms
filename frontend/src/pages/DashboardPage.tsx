import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Monitor, Wifi, WifiOff, AlertTriangle, Wrench, PlusCircle } from 'lucide-react'
import { devicesApi } from '../api/resources'
import { alertsApi } from '../api/monitoring'
import { ticketsApi } from '../api/maintenance'
import { settingsApi } from '../api/settings'
import { useAuth } from '../auth/AuthContext'
import { useTheme } from '../theme/ThemeContext'
import type { WidgetPlacement } from '../api/settings'
import type { Device } from '../types'

function StatCard({
  label,
  value,
  icon: Icon,
  color,
}: {
  label: string
  value: number
  icon: React.ElementType
  color: string
}) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-slate-500">{label}</p>
          <p className="mt-1 text-3xl font-bold text-slate-900">{value}</p>
        </div>
        <div className={`rounded-xl p-3 ${color}`}>
          <Icon size={24} className="text-white" />
        </div>
      </div>
    </div>
  )
}

const DEFAULT_WIDGETS: WidgetPlacement[] = [
  { code: 'stat_total_devices', visible: true, order: 0, column: 0 },
  { code: 'stat_online', visible: true, order: 1, column: 0 },
  { code: 'stat_offline', visible: true, order: 2, column: 0 },
  { code: 'stat_warning', visible: true, order: 3, column: 0 },
  { code: 'stat_alerts', visible: true, order: 4, column: 0 },
  { code: 'recent_devices', visible: true, order: 5, column: 1 },
  { code: 'system_status', visible: true, order: 6, column: 1 },
]

export default function DashboardPage() {
  const { theme } = useTheme()
  const { hasPermission } = useAuth()
  const canRegister = hasPermission('devices.create')
  const [devices, setDevices] = useState<Device[]>([])
  const [alertSummary, setAlertSummary] = useState({ active_count: 0, critical: 0 })
  const [ticketSummary, setTicketSummary] = useState({ open_count: 0 })
  const [widgets, setWidgets] = useState<WidgetPlacement[]>(DEFAULT_WIDGETS)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      devicesApi.list({ page_size: 500 }),
      alertsApi.summary().catch(() => ({ data: { active_count: 0, critical: 0 } })),
      ticketsApi.summary().catch(() => ({ data: { open_count: 0 } })),
      settingsApi.dashboardLayout().catch(() => null),
    ]).then(([devRes, alertRes, ticketRes, layoutRes]) => {
      setDevices(devRes.data.results)
      setAlertSummary(alertRes.data)
      setTicketSummary(ticketRes.data)
      if (layoutRes?.data?.layout?.widgets) {
        setWidgets(layoutRes.data.layout.widgets)
      }
    }).finally(() => setLoading(false))
  }, [])

  const stats = {
    total: devices.length,
    online: devices.filter((d) => d.status === 'ONLINE').length,
    offline: devices.filter((d) => d.status === 'OFFLINE').length,
    warning: devices.filter((d) => d.status === 'WARNING').length,
    monitoring: devices.filter((d) => d.monitoring_enabled).length,
  }

  const isVisible = (code: string) => widgets.find((w) => w.code === code)?.visible !== false

  if (loading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
      </div>
    )
  }

  return (
    <div>
      <div className="mb-8 flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">{theme.dashboard_title}</h1>
          <p className="text-slate-500">{theme.hospital_name} — live IT infrastructure monitoring</p>
        </div>
        {canRegister && (
          <Link
            to="/devices/register"
            className="inline-flex items-center gap-2 rounded-lg px-4 py-2.5 text-sm font-medium text-white hover:opacity-90"
            style={{ backgroundColor: 'var(--hitms-primary, #2563eb)' }}
          >
            <PlusCircle size={18} />
            Register Device
          </Link>
        )}
      </div>

      {devices.length === 0 && canRegister && (
        <div className="mb-8 rounded-xl border border-blue-200 bg-blue-50 px-6 py-5">
          <h3 className="font-semibold text-blue-900">Get started with live monitoring</h3>
          <p className="mt-1 text-sm text-blue-800">
            No devices are registered yet. Register hospital PCs, servers, printers, and network equipment to begin real-time monitoring.
          </p>
          <Link
            to="/devices/register"
            className="mt-3 inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
          >
            <PlusCircle size={16} /> Register your first device
          </Link>
        </div>
      )}

      <div className="mb-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        {isVisible('stat_total_devices') && (
          <StatCard label="Total Devices" value={stats.total} icon={Monitor} color="bg-blue-600" />
        )}
        {isVisible('stat_online') && (
          <StatCard label="Online" value={stats.online} icon={Wifi} color="bg-green-600" />
        )}
        {isVisible('stat_offline') && (
          <StatCard label="Offline" value={stats.offline} icon={WifiOff} color="bg-red-600" />
        )}
        {isVisible('stat_warning') && (
          <StatCard label="Warning" value={stats.warning} icon={AlertTriangle} color="bg-yellow-500" />
        )}
        {isVisible('stat_alerts') && (
          <StatCard label="Active Alerts" value={alertSummary.active_count} icon={AlertTriangle} color="bg-orange-600" />
        )}
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        {isVisible('recent_devices') && (
          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
            <h3 className="mb-4 font-semibold text-slate-800">Recent Devices</h3>
            {devices.length === 0 ? (
              <div className="py-8 text-center text-slate-500">
                <Monitor className="mx-auto mb-2 text-slate-300" size={40} />
                <p>No devices registered yet.</p>
                <Link to="/devices/register" className="mt-2 inline-block text-blue-600 hover:underline">
                  Register your first device
                </Link>
              </div>
            ) : (
              <div className="space-y-3">
                {devices.slice(0, 8).map((d) => (
                  <Link
                    key={d.id}
                    to={`/devices/${d.id}`}
                    className="flex items-center justify-between rounded-lg border border-slate-100 px-4 py-3 hover:bg-slate-50"
                  >
                    <div>
                      <p className="font-medium text-slate-800">{d.name}</p>
                      <p className="text-xs text-slate-500">{d.asset_id}</p>
                    </div>
                    <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${
                      d.status === 'ONLINE' ? 'bg-green-100 text-green-700' :
                      d.status === 'OFFLINE' ? 'bg-red-100 text-red-700' :
                      'bg-gray-100 text-gray-600'
                    }`}>
                      {d.status}
                    </span>
                  </Link>
                ))}
              </div>
            )}
          </div>
        )}

        {isVisible('system_status') && (
          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
            <h3 className="mb-4 font-semibold text-slate-800">System Status</h3>
            <div className="space-y-4">
              <div className="flex items-center justify-between rounded-lg bg-green-50 px-4 py-3">
                <span className="text-sm text-green-800">Backend API</span>
                <span className="text-xs font-medium text-green-600">Connected</span>
              </div>
              <div className="flex items-center justify-between rounded-lg bg-blue-50 px-4 py-3">
                <span className="text-sm text-blue-800">Monitoring Enabled</span>
                <span className="text-xs font-medium text-blue-600">{stats.monitoring} devices</span>
              </div>
              <div className="flex items-center justify-between rounded-lg bg-slate-50 px-4 py-3">
                <span className="flex items-center gap-2 text-sm text-slate-700">
                  <AlertTriangle size={16} /> Critical Alerts
                </span>
                <Link to="/alerts" className="text-xs font-medium text-orange-600 hover:underline">
                  {alertSummary.critical} critical
                </Link>
              </div>
              <div className="flex items-center justify-between rounded-lg bg-slate-50 px-4 py-3">
                <span className="flex items-center gap-2 text-sm text-slate-700">
                  <Wrench size={16} /> Open Tickets
                </span>
                <Link to="/tickets" className="text-xs font-medium text-blue-600 hover:underline">
                  {ticketSummary.open_count} open
                </Link>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
