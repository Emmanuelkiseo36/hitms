export default function PlaceholderPage({ title, phase }: { title: string; phase: string }) {
  return (
    <div className="flex h-96 flex-col items-center justify-center rounded-xl border border-dashed border-slate-300 bg-white">
      <h2 className="text-xl font-semibold text-slate-700">{title}</h2>
      <p className="mt-2 text-sm text-slate-500">Coming in {phase}</p>
      <p className="mt-4 max-w-md text-center text-xs text-slate-400">
        Backend API foundation is in place. Full UI implementation follows the development roadmap.
      </p>
    </div>
  )
}
