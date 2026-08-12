import { FormEvent, useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  departmentsApi,
  deviceTypesApi,
  devicesApi,
  locationsApi,
} from '../api/resources'
import type {
  Building,
  Department,
  DeviceType,
  DuplicateWarning,
  Floor,
  Room,
} from '../types'

const MONITORING_PROTOCOLS = ['NONE', 'AGENT', 'SNMP', 'MANUAL']
const CRITICALITY = ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']
const CONDITIONS = ['NEW', 'GOOD', 'FAIR', 'POOR', 'DAMAGED']

export default function RegisterDevicePage() {
  const navigate = useNavigate()
  const [step, setStep] = useState(1)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [warnings, setWarnings] = useState<DuplicateWarning[]>([])

  const [deviceTypes, setDeviceTypes] = useState<DeviceType[]>([])
  const [departments, setDepartments] = useState<Department[]>([])
  const [buildings, setBuildings] = useState<Building[]>([])
  const [floors, setFloors] = useState<Floor[]>([])
  const [rooms, setRooms] = useState<Room[]>([])

  const [form, setForm] = useState({
    name: '',
    asset_id: '',
    auto_generate_asset_id: true,
    device_type: '',
    manufacturer: '',
    model: '',
    serial_number: '',
    description: '',
    ip_address: '',
    mac_address: '',
    hostname: '',
    network_segment: '',
    monitoring_protocol: 'NONE',
    department: '',
    building: '',
    floor: '',
    room: '',
    purchase_date: '',
    purchase_price: '',
    warranty_start: '',
    warranty_expiry: '',
    condition: 'GOOD',
    criticality: 'MEDIUM',
    monitoring_enabled: false,
    monitoring_interval: 60,
    confirm_duplicates: false,
  })

  useEffect(() => {
    Promise.all([
      deviceTypesApi.list(),
      departmentsApi.list(),
      locationsApi.buildings(),
    ]).then(([types, depts, bldgs]) => {
      setDeviceTypes(types.data.results)
      setDepartments(depts.data.results)
      setBuildings(bldgs.data.results)
    })
  }, [])

  useEffect(() => {
    if (form.building) {
      locationsApi.floors(Number(form.building)).then(({ data }) => setFloors(data.results))
    } else {
      setFloors([])
      setRooms([])
    }
  }, [form.building])

  useEffect(() => {
    if (form.floor) {
      locationsApi.rooms(Number(form.floor)).then(({ data }) => setRooms(data.results))
    } else {
      setRooms([])
    }
  }, [form.floor])

  const update = (field: string, value: string | boolean | number) => {
    setForm((prev) => ({ ...prev, [field]: value }))
  }

  const generateAssetId = async () => {
    if (!form.device_type) return
    const { data } = await devicesApi.generateAssetId(Number(form.device_type))
    update('asset_id', data.asset_id)
  }

  useEffect(() => {
    if (form.auto_generate_asset_id && form.device_type) {
      generateAssetId()
    }
  }, [form.device_type, form.auto_generate_asset_id])

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setError('')
    setWarnings([])
    setLoading(true)

    const payload: Record<string, unknown> = {
      name: form.name,
      auto_generate_asset_id: form.auto_generate_asset_id,
      confirm_duplicates: form.confirm_duplicates,
      device_type: Number(form.device_type),
      manufacturer: form.manufacturer,
      model: form.model,
      serial_number: form.serial_number,
      description: form.description,
      ip_address: form.ip_address || null,
      mac_address: form.mac_address,
      hostname: form.hostname,
      network_segment: form.network_segment,
      monitoring_protocol: form.monitoring_protocol,
      department: form.department ? Number(form.department) : null,
      building: form.building ? Number(form.building) : null,
      floor: form.floor ? Number(form.floor) : null,
      room: form.room ? Number(form.room) : null,
      purchase_date: form.purchase_date || null,
      purchase_price: form.purchase_price || null,
      warranty_start: form.warranty_start || null,
      warranty_expiry: form.warranty_expiry || null,
      condition: form.condition,
      criticality: form.criticality,
      monitoring_enabled: form.monitoring_enabled,
      monitoring_interval: form.monitoring_interval,
    }

    if (!form.auto_generate_asset_id) {
      payload.asset_id = form.asset_id
    }

    try {
      const { data } = await devicesApi.create(payload)
      navigate(`/devices/${data.id}`)
    } catch (err: unknown) {
      const axiosErr = err as { response?: { data?: { duplicate_warnings?: DuplicateWarning[]; message?: string; details?: Record<string, string> } } }
      const data = axiosErr.response?.data
      if (data?.duplicate_warnings) {
        setWarnings(data.duplicate_warnings)
        setError(data.message || 'Potential duplicates detected.')
      } else if (data?.details) {
        setError(Object.values(data.details).flat().join(' '))
      } else {
        setError(data?.message || 'Failed to register device.')
      }
    } finally {
      setLoading(false)
    }
  }

  const steps = ['Device Type', 'Asset Info', 'Location', 'Network', 'Monitoring']

  return (
    <div className="mx-auto max-w-3xl">
      <h1 className="mb-2 text-2xl font-bold text-slate-900">Register Device</h1>
      <p className="mb-6 text-slate-500">Add a new IT asset to the hospital inventory</p>

      <div className="mb-8 flex gap-2">
        {steps.map((label, i) => (
          <button
            key={label}
            type="button"
            onClick={() => setStep(i + 1)}
            className={`flex-1 rounded-lg py-2 text-xs font-medium transition ${
              step === i + 1
                ? 'bg-blue-600 text-white'
                : step > i + 1
                ? 'bg-blue-100 text-blue-700'
                : 'bg-slate-100 text-slate-500'
            }`}
          >
            {i + 1}. {label}
          </button>
        ))}
      </div>

      {error && (
        <div className="mb-4 rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">
          {error}
          {warnings.length > 0 && (
            <ul className="mt-2 list-disc pl-4">
              {warnings.map((w, i) => (
                <li key={i}>{w.message}</li>
              ))}
            </ul>
          )}
          {warnings.length > 0 && !form.confirm_duplicates && (
            <button
              type="button"
              onClick={() => update('confirm_duplicates', true)}
              className="mt-2 text-red-800 underline"
            >
              Confirm and proceed anyway
            </button>
          )}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-6 rounded-xl border border-slate-200 bg-white p-8 shadow-sm">
        {step === 1 && (
          <div className="space-y-4">
            <h3 className="font-semibold text-slate-800">Select Device Type</h3>
            <div className="grid gap-3 sm:grid-cols-2">
              {deviceTypes.map((dt) => (
                <label
                  key={dt.id}
                  className={`cursor-pointer rounded-lg border-2 p-4 transition ${
                    form.device_type === String(dt.id)
                      ? 'border-blue-600 bg-blue-50'
                      : 'border-slate-200 hover:border-slate-300'
                  }`}
                >
                  <input
                    type="radio"
                    name="device_type"
                    value={dt.id}
                    checked={form.device_type === String(dt.id)}
                    onChange={(e) => update('device_type', e.target.value)}
                    className="sr-only"
                  />
                  <p className="font-medium">{dt.name}</p>
                  <p className="text-xs text-slate-500">{dt.asset_prefix}XXXX</p>
                </label>
              ))}
            </div>
          </div>
        )}

        {step === 2 && (
          <div className="space-y-4">
            <h3 className="font-semibold text-slate-800">Asset Information</h3>
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="sm:col-span-2">
                <label className="mb-1 block text-sm font-medium">Device Name *</label>
                <input
                  required
                  value={form.name}
                  onChange={(e) => update('name', e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-4 py-2"
                  placeholder="e.g., Laboratory Workstation 01"
                />
              </div>
              <div>
                <label className="mb-1 flex items-center gap-2 text-sm font-medium">
                  <input
                    type="checkbox"
                    checked={form.auto_generate_asset_id}
                    onChange={(e) => update('auto_generate_asset_id', e.target.checked)}
                  />
                  Auto-generate Asset ID
                </label>
                <input
                  value={form.asset_id}
                  onChange={(e) => update('asset_id', e.target.value)}
                  disabled={form.auto_generate_asset_id}
                  className="w-full rounded-lg border border-slate-300 px-4 py-2 disabled:bg-slate-100"
                />
              </div>
              <div>
                <label className="mb-1 block text-sm font-medium">Serial Number</label>
                <input
                  value={form.serial_number}
                  onChange={(e) => update('serial_number', e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-4 py-2"
                />
              </div>
              <div>
                <label className="mb-1 block text-sm font-medium">Manufacturer</label>
                <input
                  value={form.manufacturer}
                  onChange={(e) => update('manufacturer', e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-4 py-2"
                />
              </div>
              <div>
                <label className="mb-1 block text-sm font-medium">Model</label>
                <input
                  value={form.model}
                  onChange={(e) => update('model', e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-4 py-2"
                />
              </div>
              <div>
                <label className="mb-1 block text-sm font-medium">Condition</label>
                <select
                  value={form.condition}
                  onChange={(e) => update('condition', e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-4 py-2"
                >
                  {CONDITIONS.map((c) => (
                    <option key={c} value={c}>{c}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="mb-1 block text-sm font-medium">Criticality</label>
                <select
                  value={form.criticality}
                  onChange={(e) => update('criticality', e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-4 py-2"
                >
                  {CRITICALITY.map((c) => (
                    <option key={c} value={c}>{c}</option>
                  ))}
                </select>
              </div>
              <div className="sm:col-span-2">
                <label className="mb-1 block text-sm font-medium">Description</label>
                <textarea
                  value={form.description}
                  onChange={(e) => update('description', e.target.value)}
                  rows={3}
                  className="w-full rounded-lg border border-slate-300 px-4 py-2"
                />
              </div>
            </div>
          </div>
        )}

        {step === 3 && (
          <div className="space-y-4">
            <h3 className="font-semibold text-slate-800">Organizational Assignment</h3>
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label className="mb-1 block text-sm font-medium">Department</label>
                <select
                  value={form.department}
                  onChange={(e) => update('department', e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-4 py-2"
                >
                  <option value="">Select department</option>
                  {departments.map((d) => (
                    <option key={d.id} value={d.id}>{d.name}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="mb-1 block text-sm font-medium">Building</label>
                <select
                  value={form.building}
                  onChange={(e) => update('building', e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-4 py-2"
                >
                  <option value="">Select building</option>
                  {buildings.map((b) => (
                    <option key={b.id} value={b.id}>{b.name}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="mb-1 block text-sm font-medium">Floor</label>
                <select
                  value={form.floor}
                  onChange={(e) => update('floor', e.target.value)}
                  disabled={!form.building}
                  className="w-full rounded-lg border border-slate-300 px-4 py-2 disabled:bg-slate-100"
                >
                  <option value="">Select floor</option>
                  {floors.map((f) => (
                    <option key={f.id} value={f.id}>{f.name}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="mb-1 block text-sm font-medium">Room</label>
                <select
                  value={form.room}
                  onChange={(e) => update('room', e.target.value)}
                  disabled={!form.floor}
                  className="w-full rounded-lg border border-slate-300 px-4 py-2 disabled:bg-slate-100"
                >
                  <option value="">Select room</option>
                  {rooms.map((r) => (
                    <option key={r.id} value={r.id}>{r.name}</option>
                  ))}
                </select>
              </div>
            </div>
          </div>
        )}

        {step === 4 && (
          <div className="space-y-4">
            <h3 className="font-semibold text-slate-800">Network Information</h3>
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label className="mb-1 block text-sm font-medium">IP Address</label>
                <input
                  value={form.ip_address}
                  onChange={(e) => update('ip_address', e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-4 py-2 font-mono"
                  placeholder="192.168.1.100"
                />
              </div>
              <div>
                <label className="mb-1 block text-sm font-medium">MAC Address</label>
                <input
                  value={form.mac_address}
                  onChange={(e) => update('mac_address', e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-4 py-2 font-mono"
                  placeholder="AA:BB:CC:DD:EE:FF"
                />
              </div>
              <div>
                <label className="mb-1 block text-sm font-medium">Hostname</label>
                <input
                  value={form.hostname}
                  onChange={(e) => update('hostname', e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-4 py-2"
                />
              </div>
              <div>
                <label className="mb-1 block text-sm font-medium">Network Segment</label>
                <input
                  value={form.network_segment}
                  onChange={(e) => update('network_segment', e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-4 py-2"
                  placeholder="192.168.1.0/24"
                />
              </div>
            </div>
          </div>
        )}

        {step === 5 && (
          <div className="space-y-4">
            <h3 className="font-semibold text-slate-800">Monitoring Configuration</h3>
            <label className="flex items-center gap-3 rounded-lg border border-slate-200 p-4">
              <input
                type="checkbox"
                checked={form.monitoring_enabled}
                onChange={(e) => update('monitoring_enabled', e.target.checked)}
                className="h-4 w-4"
              />
              <div>
                <p className="font-medium">Enable Monitoring</p>
                <p className="text-sm text-slate-500">
                  Device will appear in monitoring dashboard when agent is enrolled
                </p>
              </div>
            </label>
            {form.monitoring_enabled && (
              <>
                <div>
                  <label className="mb-1 block text-sm font-medium">Monitoring Protocol</label>
                  <select
                    value={form.monitoring_protocol}
                    onChange={(e) => update('monitoring_protocol', e.target.value)}
                    className="w-full rounded-lg border border-slate-300 px-4 py-2"
                  >
                    {MONITORING_PROTOCOLS.map((p) => (
                      <option key={p} value={p}>{p}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="mb-1 block text-sm font-medium">Heartbeat Interval (seconds)</label>
                  <input
                    type="number"
                    min={30}
                    value={form.monitoring_interval}
                    onChange={(e) => update('monitoring_interval', Number(e.target.value))}
                    className="w-full rounded-lg border border-slate-300 px-4 py-2"
                  />
                </div>
              </>
            )}
          </div>
        )}

        <div className="flex justify-between border-t border-slate-100 pt-6">
          {step > 1 ? (
            <button
              type="button"
              onClick={() => setStep(step - 1)}
              className="rounded-lg border border-slate-300 px-6 py-2 text-sm font-medium hover:bg-slate-50"
            >
              Previous
            </button>
          ) : (
            <div />
          )}
          {step < 5 ? (
            <button
              type="button"
              onClick={() => setStep(step + 1)}
              disabled={step === 1 && !form.device_type}
              className="rounded-lg bg-blue-600 px-6 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
            >
              Next
            </button>
          ) : (
            <button
              type="submit"
              disabled={loading || !form.name || !form.device_type}
              className="rounded-lg bg-green-600 px-6 py-2 text-sm font-medium text-white hover:bg-green-700 disabled:opacity-50"
            >
              {loading ? 'Saving...' : 'Register Device'}
            </button>
          )}
        </div>
      </form>
    </div>
  )
}
