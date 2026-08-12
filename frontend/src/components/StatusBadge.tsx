const colors: Record<string, string> = {
  ONLINE: 'bg-green-100 text-green-800 border-green-200',
  OFFLINE: 'bg-red-100 text-red-800 border-red-200',
  WARNING: 'bg-yellow-100 text-yellow-800 border-yellow-200',
  UNKNOWN: 'bg-gray-100 text-gray-700 border-gray-200',
  MAINTENANCE: 'bg-blue-100 text-blue-800 border-blue-200',
  RETIRED: 'bg-slate-100 text-slate-600 border-slate-200',
}

export default function StatusBadge({ status }: { status: string }) {
  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium ${
        colors[status] || colors.UNKNOWN
      }`}
    >
      {status}
    </span>
  )
}
