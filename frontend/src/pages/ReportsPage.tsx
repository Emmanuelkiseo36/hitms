import { useEffect, useState } from 'react'
import { Download, FileText } from 'lucide-react'
import { reportsApi } from '../api/phase4'
import type { ReportSummary } from '../api/phase4'

export default function ReportsPage() {
  const [summary, setSummary] = useState<ReportSummary | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    reportsApi.summary().then(({ data }) => setSummary(data)).finally(() => setLoading(false))
  }, [])

  const download = async (type: string, format: string) => {
    const { data } = await reportsApi.export(type, format)
    const blob = new Blob([data as BlobPart])
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${type}.${format === 'excel' ? 'xlsx' : format}`
    a.click()
    URL.revokeObjectURL(url)
  }

  if (loading || !summary) {
    return (
      <div className="flex h-64 items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
      </div>
    )
  }

  const reports = [
    { type: 'devices', title: 'Device Report', formats: ['csv', 'excel', 'pdf'] },
    { type: 'alerts', title: 'Alert Report', formats: ['csv'] },
    { type: 'maintenance', title: 'Maintenance Report', formats: ['csv'] },
  ]

  return (
    <div>
      <h1 className="mb-2 text-2xl font-bold">Reports</h1>
      <p className="mb-6 text-slate-500">Generate and export IT infrastructure reports</p>

      <div className="mb-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-xl border bg-white p-4 shadow-sm">
          <p className="text-sm text-slate-500">Total Devices</p>
          <p className="text-2xl font-bold">{summary.total_devices}</p>
        </div>
        <div className="rounded-xl border bg-green-50 p-4">
          <p className="text-sm text-green-600">Online</p>
          <p className="text-2xl font-bold text-green-800">{summary.online}</p>
        </div>
        <div className="rounded-xl border bg-red-50 p-4">
          <p className="text-sm text-red-600">Offline</p>
          <p className="text-2xl font-bold text-red-800">{summary.offline}</p>
        </div>
        <div className="rounded-xl border bg-orange-50 p-4">
          <p className="text-sm text-orange-600">Open Alerts</p>
          <p className="text-2xl font-bold text-orange-800">{summary.open_alerts}</p>
        </div>
      </div>

      <div className="space-y-4">
        {reports.map((r) => (
          <div key={r.type} className="flex flex-wrap items-center justify-between gap-4 rounded-xl border bg-white p-6 shadow-sm">
            <div className="flex items-center gap-3">
              <FileText className="text-blue-600" size={24} />
              <div>
                <h3 className="font-semibold">{r.title}</h3>
                <p className="text-sm text-slate-500">Export real data from the database</p>
              </div>
            </div>
            <div className="flex gap-2">
              {r.formats.map((fmt) => (
                <button
                  key={fmt}
                  onClick={() => download(r.type, fmt)}
                  className="inline-flex items-center gap-1 rounded-lg border px-3 py-2 text-sm hover:bg-slate-50"
                >
                  <Download size={14} /> {fmt.toUpperCase()}
                </button>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
