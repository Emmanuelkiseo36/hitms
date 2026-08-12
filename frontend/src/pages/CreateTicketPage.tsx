import { FormEvent, useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ticketsApi } from '../api/maintenance'
import { devicesApi, departmentsApi } from '../api/resources'
import type { Device, Department } from '../types'

const CATEGORIES = ['HARDWARE', 'SOFTWARE', 'NETWORK', 'PRINTER', 'SERVER', 'SECURITY', 'PERFORMANCE', 'PREVENTIVE', 'OTHER']
const PRIORITIES = ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']

export default function CreateTicketPage() {
  const navigate = useNavigate()
  const [devices, setDevices] = useState<Device[]>([])
  const [departments, setDepartments] = useState<Department[]>([])
  const [loading, setLoading] = useState(false)
  const [form, setForm] = useState({
    title: '', description: '', device: '', department: '',
    priority: 'MEDIUM', category: 'OTHER',
  })

  useEffect(() => {
    Promise.all([devicesApi.list(), departmentsApi.list()]).then(([d, dept]) => {
      setDevices(d.data.results)
      setDepartments(dept.data.results)
    })
  }, [])

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setLoading(true)
    try {
      const { data } = await ticketsApi.create({
        title: form.title,
        description: form.description,
        device: form.device ? Number(form.device) : null,
        department: form.department ? Number(form.department) : null,
        priority: form.priority,
        category: form.category,
      })
      navigate(`/tickets/${data.id}`)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="mx-auto max-w-2xl">
      <h1 className="mb-6 text-2xl font-bold">Create Maintenance Ticket</h1>
      <form onSubmit={handleSubmit} className="space-y-4 rounded-xl border bg-white p-8 shadow-sm">
        <div>
          <label className="mb-1 block text-sm font-medium">Title *</label>
          <input required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })}
            className="w-full rounded-lg border px-4 py-2" />
        </div>
        <div>
          <label className="mb-1 block text-sm font-medium">Description *</label>
          <textarea required rows={4} value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })}
            className="w-full rounded-lg border px-4 py-2" />
        </div>
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="mb-1 block text-sm font-medium">Device</label>
            <select value={form.device} onChange={(e) => setForm({ ...form, device: e.target.value })}
              className="w-full rounded-lg border px-4 py-2">
              <option value="">None</option>
              {devices.map((d) => <option key={d.id} value={d.id}>{d.asset_id} - {d.name}</option>)}
            </select>
          </div>
          <div>
            <label className="mb-1 block text-sm font-medium">Department</label>
            <select value={form.department} onChange={(e) => setForm({ ...form, department: e.target.value })}
              className="w-full rounded-lg border px-4 py-2">
              <option value="">None</option>
              {departments.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
            </select>
          </div>
          <div>
            <label className="mb-1 block text-sm font-medium">Priority</label>
            <select value={form.priority} onChange={(e) => setForm({ ...form, priority: e.target.value })}
              className="w-full rounded-lg border px-4 py-2">
              {PRIORITIES.map((p) => <option key={p} value={p}>{p}</option>)}
            </select>
          </div>
          <div>
            <label className="mb-1 block text-sm font-medium">Category</label>
            <select value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}
              className="w-full rounded-lg border px-4 py-2">
              {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
            </select>
          </div>
        </div>
        <button type="submit" disabled={loading}
          className="rounded-lg bg-blue-600 px-6 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50">
          {loading ? 'Creating...' : 'Create Ticket'}
        </button>
      </form>
    </div>
  )
}
