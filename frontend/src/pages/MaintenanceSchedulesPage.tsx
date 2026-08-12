import { useEffect, useState } from 'react'
import { schedulesApi } from '../api/maintenance'
import type { MaintenanceSchedule } from '../api/maintenance'

export default function MaintenanceSchedulesPage() {
  const [schedules, setSchedules] = useState<MaintenanceSchedule[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    schedulesApi.list().then(({ data }) => setSchedules(data.results)).finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
      </div>
    )
  }

  return (
    <div>
      <h1 className="mb-2 text-2xl font-bold">Preventive Maintenance Schedules</h1>
      <p className="mb-6 text-slate-500">Scheduled maintenance tasks for hospital IT assets</p>

      <div className="overflow-hidden rounded-xl border bg-white shadow-sm">
        <table className="w-full text-left text-sm">
          <thead className="border-b bg-slate-50">
            <tr>
              <th className="px-6 py-3 font-medium text-slate-600">Title</th>
              <th className="px-6 py-3 font-medium text-slate-600">Device</th>
              <th className="px-6 py-3 font-medium text-slate-600">Frequency</th>
              <th className="px-6 py-3 font-medium text-slate-600">Next Due</th>
              <th className="px-6 py-3 font-medium text-slate-600">Technician</th>
              <th className="px-6 py-3 font-medium text-slate-600">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y">
            {schedules.map((s) => (
              <tr key={s.id} className="hover:bg-slate-50">
                <td className="px-6 py-4 font-medium">{s.title}</td>
                <td className="px-6 py-4">{s.device_asset_id}</td>
                <td className="px-6 py-4">{s.frequency}</td>
                <td className="px-6 py-4">{new Date(s.next_due_date).toLocaleDateString()}</td>
                <td className="px-6 py-4">{s.technician_name || '—'}</td>
                <td className="px-6 py-4">
                  {s.is_overdue ? (
                    <span className="rounded-full bg-red-100 px-2 py-0.5 text-xs text-red-700">Overdue</span>
                  ) : (
                    <span className="rounded-full bg-green-100 px-2 py-0.5 text-xs text-green-700">Active</span>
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
