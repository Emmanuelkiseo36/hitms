import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Plus } from 'lucide-react'
import { ticketsApi } from '../api/maintenance'
import type { MaintenanceTicket } from '../api/maintenance'

const statusColors: Record<string, string> = {
  OPEN: 'bg-blue-100 text-blue-800',
  ASSIGNED: 'bg-purple-100 text-purple-800',
  IN_PROGRESS: 'bg-yellow-100 text-yellow-800',
  WAITING: 'bg-orange-100 text-orange-800',
  RESOLVED: 'bg-green-100 text-green-800',
  CLOSED: 'bg-gray-100 text-gray-600',
  CANCELLED: 'bg-gray-100 text-gray-500',
}

export default function TicketsPage() {
  const [tickets, setTickets] = useState<MaintenanceTicket[]>([])
  const [summary, setSummary] = useState({ open_count: 0, overdue_schedules: 0 })
  const [filter, setFilter] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const params: Record<string, string> = {}
    if (filter) params.status = filter
    Promise.all([
      ticketsApi.list(params),
      ticketsApi.summary(),
    ]).then(([list, sum]) => {
      setTickets(list.data.results)
      setSummary(sum.data)
    }).finally(() => setLoading(false))
  }, [filter])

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
          <h1 className="text-2xl font-bold text-slate-900">Maintenance Tickets</h1>
          <p className="text-slate-500">{summary.open_count} open tickets</p>
        </div>
        <Link
          to="/tickets/create"
          className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-700"
        >
          <Plus size={18} /> Create Ticket
        </Link>
      </div>

      <div className="mb-4 flex flex-wrap gap-2">
        {['', 'OPEN', 'ASSIGNED', 'IN_PROGRESS', 'RESOLVED'].map((s) => (
          <button
            key={s || 'all'}
            onClick={() => setFilter(s)}
            className={`rounded-lg px-3 py-1.5 text-sm ${filter === s ? 'bg-blue-600 text-white' : 'bg-slate-100 text-slate-600'}`}
          >
            {s || 'All'}
          </button>
        ))}
      </div>

      <div className="overflow-hidden rounded-xl border bg-white shadow-sm">
        <table className="w-full text-left text-sm">
          <thead className="border-b bg-slate-50">
            <tr>
              <th className="px-6 py-3 font-medium text-slate-600">Ticket ID</th>
              <th className="px-6 py-3 font-medium text-slate-600">Title</th>
              <th className="px-6 py-3 font-medium text-slate-600">Device</th>
              <th className="px-6 py-3 font-medium text-slate-600">Priority</th>
              <th className="px-6 py-3 font-medium text-slate-600">Status</th>
              <th className="px-6 py-3 font-medium text-slate-600">Technician</th>
            </tr>
          </thead>
          <tbody className="divide-y">
            {tickets.map((t) => (
              <tr key={t.id} className="hover:bg-slate-50">
                <td className="px-6 py-4">
                  <Link to={`/tickets/${t.id}`} className="font-mono text-blue-600 hover:underline">{t.ticket_id}</Link>
                </td>
                <td className="px-6 py-4">{t.title}</td>
                <td className="px-6 py-4">{t.device_asset_id || '—'}</td>
                <td className="px-6 py-4">{t.priority}</td>
                <td className="px-6 py-4">
                  <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${statusColors[t.status] || ''}`}>{t.status}</span>
                </td>
                <td className="px-6 py-4">{t.technician_name || '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
