import { useEffect, useState } from 'react'
import { locationsApi } from '../api/resources'
import type { Building, Floor, Room } from '../types'

export default function LocationsPage() {
  const [buildings, setBuildings] = useState<Building[]>([])
  const [floors, setFloors] = useState<Floor[]>([])
  const [rooms, setRooms] = useState<Room[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      locationsApi.buildings(),
      locationsApi.floors(),
      locationsApi.rooms(),
    ]).then(([b, f, r]) => {
      setBuildings(b.data.results)
      setFloors(f.data.results)
      setRooms(r.data.results)
    }).finally(() => setLoading(false))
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
      <h1 className="mb-2 text-2xl font-bold text-slate-900">Locations</h1>
      <p className="mb-6 text-slate-500">Buildings, floors, and rooms</p>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h3 className="mb-4 font-semibold">Buildings ({buildings.length})</h3>
          <ul className="space-y-2">
            {buildings.map((b) => (
              <li key={b.id} className="rounded-lg bg-slate-50 px-3 py-2 text-sm">
                <span className="font-medium">{b.name}</span>
                <span className="ml-2 font-mono text-xs text-slate-500">{b.code}</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h3 className="mb-4 font-semibold">Floors ({floors.length})</h3>
          <ul className="space-y-2">
            {floors.map((f) => (
              <li key={f.id} className="rounded-lg bg-slate-50 px-3 py-2 text-sm">
                <span className="font-medium">{f.name}</span>
                <span className="ml-2 text-xs text-slate-500">{f.building_name}</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h3 className="mb-4 font-semibold">Rooms ({rooms.length})</h3>
          <ul className="space-y-2">
            {rooms.map((r) => (
              <li key={r.id} className="rounded-lg bg-slate-50 px-3 py-2 text-sm">
                <span className="font-medium">{r.name}</span>
                <span className="ml-2 text-xs text-slate-500">{r.floor_name}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  )
}
