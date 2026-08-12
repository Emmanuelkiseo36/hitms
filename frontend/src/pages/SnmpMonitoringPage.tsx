import { useEffect, useState } from 'react'
import { Network, Play, Plus } from 'lucide-react'
import { snmpApi } from '../api/phase4'
import { devicesApi } from '../api/resources'
import type { SnmpCredential } from '../api/phase4'
import type { Device } from '../types'

export default function SnmpMonitoringPage() {
  const [credentials, setCredentials] = useState<SnmpCredential[]>([])
  const [devices, setDevices] = useState<Device[]>([])
  const [loading, setLoading] = useState(true)
  const [message, setMessage] = useState('')

  const load = () => {
    Promise.all([
      snmpApi.credentials(),
      devicesApi.list({ page_size: 200 }),
    ]).then(([credRes, devRes]) => {
      setCredentials(credRes.data.results || [])
      setDevices(devRes.data.results.filter((d) => d.ip_address))
    }).finally(() => setLoading(false))
  }

  useEffect(() => { load() }, [])

  const addCredential = async () => {
    const deviceId = window.prompt('Device ID (must have IP address):')
    if (!deviceId) return
    const community = window.prompt('SNMP community string:', 'public') || 'public'
    const name = window.prompt('Credential label:', 'SNMP v2c') || 'SNMP v2c'
    try {
      await snmpApi.create({ device: Number(deviceId), name, community })
      setMessage('SNMP credential created.')
      load()
    } catch {
      setMessage('Failed to create credential.')
    }
  }

  const pollAll = async () => {
    setMessage('')
    try {
      const { data } = await snmpApi.pollAll()
      setMessage(`Polled ${data.polled} devices (${data.success} ok, ${data.failed} failed).`)
      load()
    } catch {
      setMessage('SNMP poll failed.')
    }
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
      <div className="mb-6 flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">SNMP Monitoring</h1>
          <p className="text-slate-500">Manage SNMP credentials and poll network devices</p>
        </div>
        <div className="flex gap-2">
          <button onClick={addCredential} className="inline-flex items-center gap-1 rounded-lg border px-3 py-2 text-sm hover:bg-slate-50">
            <Plus size={14} /> Add Credential
          </button>
          <button onClick={pollAll} className="inline-flex items-center gap-1 rounded-lg bg-blue-600 px-3 py-2 text-sm text-white hover:bg-blue-700">
            <Play size={14} /> Poll All
          </button>
        </div>
      </div>

      {message && (
        <div className="mb-4 rounded-lg border border-blue-200 bg-blue-50 px-4 py-2 text-sm text-blue-800">{message}</div>
      )}

      <div className="mb-6 rounded-xl border bg-white p-4 shadow-sm">
        <p className="text-sm text-slate-500">
          {devices.length} devices with IP addresses available for SNMP configuration.
          Community strings are encrypted at rest.
        </p>
      </div>

      <div className="space-y-3">
        {credentials.length === 0 ? (
          <div className="rounded-xl border border-dashed p-8 text-center text-slate-500">
            <Network className="mx-auto mb-2 text-slate-300" size={40} />
            <p>No SNMP credentials configured.</p>
          </div>
        ) : (
          credentials.map((c) => (
            <div key={c.id} className="flex flex-wrap items-center justify-between gap-4 rounded-xl border bg-white p-4 shadow-sm">
              <div>
                <p className="font-medium">{c.name}</p>
                <p className="text-sm text-slate-500">{c.asset_id} · {c.device_name} · port {c.port}</p>
                <p className="text-xs text-slate-400">
                  Last poll: {c.last_poll_at ? new Date(c.last_poll_at).toLocaleString() : 'Never'}
                  {c.last_poll_status && ` · ${c.last_poll_status}`}
                </p>
              </div>
              <span className={`rounded-full px-2 py-0.5 text-xs ${c.is_active ? 'bg-green-100 text-green-700' : 'bg-slate-100 text-slate-600'}`}>
                {c.is_active ? 'Active' : 'Inactive'}
              </span>
            </div>
          ))
        )}
      </div>
    </div>
  )
}
