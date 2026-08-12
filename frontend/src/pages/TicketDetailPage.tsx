import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { ArrowLeft } from 'lucide-react'
import { ticketsApi } from '../api/maintenance'
import type { MaintenanceTicket } from '../api/maintenance'

export default function TicketDetailPage() {
  const { id } = useParams()
  const [ticket, setTicket] = useState<MaintenanceTicket | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (id) {
      ticketsApi.get(Number(id)).then(({ data }) => setTicket(data)).finally(() => setLoading(false))
    }
  }, [id])

  const updateStatus = async (status: string) => {
    if (!ticket) return
    const notes = status === 'RESOLVED' ? 'Issue resolved by technician.' : undefined
    const { data } = await ticketsApi.updateStatus(ticket.id, status, notes)
    setTicket(data)
  }

  if (loading || !ticket) {
    return (
      <div className="flex h-64 items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
      </div>
    )
  }

  return (
    <div>
      <Link to="/tickets" className="mb-4 inline-flex items-center gap-1 text-sm text-blue-600 hover:underline">
        <ArrowLeft size={16} /> Back to Tickets
      </Link>

      <div className="mb-6 flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="font-mono text-sm text-slate-500">{ticket.ticket_id}</p>
          <h1 className="text-2xl font-bold">{ticket.title}</h1>
          <p className="mt-1 text-sm text-slate-500">
            {ticket.device_asset_id && `Device: ${ticket.device_asset_id} · `}
            Reporter: {ticket.reporter_name} · {new Date(ticket.created_at).toLocaleString()}
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          {ticket.status === 'OPEN' && (
            <button onClick={() => updateStatus('IN_PROGRESS')} className="rounded-lg bg-yellow-500 px-4 py-2 text-sm text-white">Start Work</button>
          )}
          {['OPEN', 'ASSIGNED', 'IN_PROGRESS'].includes(ticket.status) && (
            <button onClick={() => updateStatus('RESOLVED')} className="rounded-lg bg-green-600 px-4 py-2 text-sm text-white">Resolve</button>
          )}
          {ticket.status === 'RESOLVED' && (
            <button onClick={() => updateStatus('CLOSED')} className="rounded-lg bg-gray-600 px-4 py-2 text-sm text-white">Close</button>
          )}
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-xl border bg-white p-6 shadow-sm">
          <h3 className="mb-4 font-semibold">Details</h3>
          <dl className="space-y-2 text-sm">
            <div className="flex justify-between"><dt className="text-slate-500">Status</dt><dd className="font-medium">{ticket.status}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-500">Priority</dt><dd>{ticket.priority}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-500">Category</dt><dd>{ticket.category}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-500">Technician</dt><dd>{ticket.technician_name || 'Unassigned'}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-500">Department</dt><dd>{ticket.department_name || '—'}</dd></div>
          </dl>
          <p className="mt-4 text-sm text-slate-700">{ticket.description}</p>
          {ticket.resolution_notes && (
            <div className="mt-4 rounded-lg bg-green-50 p-3 text-sm text-green-800">
              <strong>Resolution:</strong> {ticket.resolution_notes}
            </div>
          )}
        </div>

        <div className="rounded-xl border bg-white p-6 shadow-sm">
          <h3 className="mb-4 font-semibold">History</h3>
          <div className="space-y-3">
            {(ticket.history || []).map((h) => (
              <div key={h.id} className="border-l-2 border-blue-200 pl-3 text-sm">
                <p className="font-medium">{h.action} — {h.user_name}</p>
                {h.new_status && <p className="text-slate-500">{h.previous_status} → {h.new_status}</p>}
                {h.notes && <p className="text-slate-600">{h.notes}</p>}
                <p className="text-xs text-slate-400">{new Date(h.created_at).toLocaleString()}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
