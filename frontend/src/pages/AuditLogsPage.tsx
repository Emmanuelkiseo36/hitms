import { useEffect, useState } from 'react'
import { auditApi } from '../api/maintenance'

interface AuditLog {
  id: number
  username: string
  action: string
  resource: string
  resource_id: string
  ip_address: string
  timestamp: string
}

export default function AuditLogsPage() {
  const [logs, setLogs] = useState<AuditLog[]>([])
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const params: Record<string, string> = {}
    if (search) params.search = search
    auditApi.list(params).then(({ data }) => setLogs(data.results)).finally(() => setLoading(false))
  }, [search])

  return (
    <div>
      <h1 className="mb-2 text-2xl font-bold">Audit Logs</h1>
      <p className="mb-6 text-slate-500">Immutable record of system actions</p>

      <input
        type="text"
        placeholder="Search actions, users, resources..."
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        className="mb-4 w-full max-w-md rounded-lg border px-4 py-2"
      />

      {loading ? (
        <div className="flex h-32 items-center justify-center">
          <div className="h-6 w-6 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
        </div>
      ) : (
        <div className="overflow-hidden rounded-xl border bg-white shadow-sm">
          <table className="w-full text-left text-sm">
            <thead className="border-b bg-slate-50">
              <tr>
                <th className="px-6 py-3 font-medium text-slate-600">Timestamp</th>
                <th className="px-6 py-3 font-medium text-slate-600">User</th>
                <th className="px-6 py-3 font-medium text-slate-600">Action</th>
                <th className="px-6 py-3 font-medium text-slate-600">Resource</th>
                <th className="px-6 py-3 font-medium text-slate-600">IP</th>
              </tr>
            </thead>
            <tbody className="divide-y">
              {logs.map((log) => (
                <tr key={log.id} className="hover:bg-slate-50">
                  <td className="px-6 py-4 text-slate-500">{new Date(log.timestamp).toLocaleString()}</td>
                  <td className="px-6 py-4">{log.username}</td>
                  <td className="px-6 py-4 font-medium">{log.action}</td>
                  <td className="px-6 py-4">{log.resource}/{log.resource_id}</td>
                  <td className="px-6 py-4 font-mono text-xs">{log.ip_address || '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
