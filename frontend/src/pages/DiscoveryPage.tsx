import { useEffect, useState } from 'react'
import { Play, Check, X } from 'lucide-react'
import { discoveryApi } from '../api/phase4'
import { deviceTypesApi } from '../api/resources'
import type { DiscoveryScan, DiscoveredDevice } from '../api/phase4'
import type { DeviceType } from '../types'

export default function DiscoveryPage() {
  const [scans, setScans] = useState<DiscoveryScan[]>([])
  const [discovered, setDiscovered] = useState<DiscoveredDevice[]>([])
  const [deviceTypes, setDeviceTypes] = useState<DeviceType[]>([])
  const [cidr, setCidr] = useState('192.168.1.0/24')
  const [scanning, setScanning] = useState(false)
  const [selectedScan, setSelectedScan] = useState<number | null>(null)

  const load = () => {
    discoveryApi.scans().then(({ data }) => {
      setScans(data.results)
      if (data.results.length && !selectedScan) {
        setSelectedScan(data.results[0].id)
      }
    })
    deviceTypesApi.list().then(({ data }) => setDeviceTypes(data.results))
  }

  useEffect(() => { load() }, [])

  useEffect(() => {
    if (selectedScan) {
      discoveryApi.discovered(selectedScan).then(({ data }) => setDiscovered(data.results))
    }
  }, [selectedScan])

  const startScan = async () => {
    setScanning(true)
    try {
      const { data } = await discoveryApi.startScan(cidr)
      setSelectedScan(data.id)
      load()
      discoveryApi.discovered(data.id).then(({ data: d }) => setDiscovered(d.results))
    } finally {
      setScanning(false)
    }
  }

  const registerDevice = async (d: DiscoveredDevice) => {
    const pcType = deviceTypes.find((t) => t.code === 'PC') || deviceTypes[0]
    if (!pcType) return
    await discoveryApi.register(d.id, pcType.id)
    if (selectedScan) discoveryApi.discovered(selectedScan).then(({ data }) => setDiscovered(data.results))
  }

  const ignoreDevice = async (d: DiscoveredDevice) => {
    await discoveryApi.ignore(d.id)
    if (selectedScan) discoveryApi.discovered(selectedScan).then(({ data }) => setDiscovered(data.results))
  }

  return (
    <div>
      <h1 className="mb-2 text-2xl font-bold">Network Discovery</h1>
      <p className="mb-6 text-slate-500">Admin-initiated authorized network scans only</p>

      <div className="mb-6 flex flex-wrap gap-3 rounded-xl border bg-white p-4 shadow-sm">
        <input
          value={cidr}
          onChange={(e) => setCidr(e.target.value)}
          placeholder="192.168.1.0/24"
          className="rounded-lg border px-4 py-2 font-mono text-sm"
        />
        <button
          onClick={startScan}
          disabled={scanning}
          className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
        >
          <Play size={16} /> {scanning ? 'Scanning...' : 'Start Scan'}
        </button>
      </div>

      <div className="mb-4 flex flex-wrap gap-2">
        {scans.map((s) => (
          <button
            key={s.id}
            onClick={() => setSelectedScan(s.id)}
            className={`rounded-lg px-3 py-1.5 text-sm ${selectedScan === s.id ? 'bg-blue-600 text-white' : 'bg-slate-100'}`}
          >
            {s.cidr} — {s.devices_found} found ({s.status})
          </button>
        ))}
      </div>

      <div className="overflow-hidden rounded-xl border bg-white shadow-sm">
        <table className="w-full text-left text-sm">
          <thead className="border-b bg-slate-50">
            <tr>
              <th className="px-6 py-3 font-medium">IP Address</th>
              <th className="px-6 py-3 font-medium">Hostname</th>
              <th className="px-6 py-3 font-medium">Protocol</th>
              <th className="px-6 py-3 font-medium">Status</th>
              <th className="px-6 py-3 font-medium">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y">
            {discovered.length === 0 ? (
              <tr><td colSpan={5} className="px-6 py-12 text-center text-slate-500">No discovered devices. Start a scan above.</td></tr>
            ) : discovered.map((d) => (
              <tr key={d.id} className="hover:bg-slate-50">
                <td className="px-6 py-4 font-mono">{d.ip_address}</td>
                <td className="px-6 py-4">{d.hostname || '—'}</td>
                <td className="px-6 py-4">{d.detected_protocol}</td>
                <td className="px-6 py-4">
                  <span className={`rounded-full px-2 py-0.5 text-xs ${
                    d.review_status === 'DISCOVERED' ? 'bg-amber-100 text-amber-700' :
                    d.review_status === 'REGISTERED' ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-600'
                  }`}>{d.review_status}</span>
                </td>
                <td className="px-6 py-4">
                  {d.review_status === 'DISCOVERED' && (
                    <div className="flex gap-2">
                      <button onClick={() => registerDevice(d)} className="inline-flex items-center gap-1 rounded bg-green-600 px-2 py-1 text-xs text-white">
                        <Check size={14} /> Register
                      </button>
                      <button onClick={() => ignoreDevice(d)} className="inline-flex items-center gap-1 rounded border px-2 py-1 text-xs text-red-600">
                        <X size={14} /> Ignore
                      </button>
                    </div>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
