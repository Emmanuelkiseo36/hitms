import { useEffect, useState } from 'react'
import { Palette, Flag, LayoutGrid, FormInput, Save, Server, Trash2 } from 'lucide-react'
import { settingsApi } from '../api/settings'
import { useTheme } from '../theme/ThemeContext'
import type { CustomFieldDefinition, FeatureFlag, ThemeConfig, WidgetPlacement } from '../api/settings'

type Tab = 'theme' | 'features' | 'dashboard' | 'fields' | 'system'

export default function SettingsPage() {
  const { theme, applyTheme, updateTheme, refreshTheme } = useTheme()
  const [tab, setTab] = useState<Tab>('theme')
  const [features, setFeatures] = useState<FeatureFlag[]>([])
  const [widgets, setWidgets] = useState<WidgetPlacement[]>([])
  const [widgetNames, setWidgetNames] = useState<Record<string, string>>({})
  const [customFields, setCustomFields] = useState<CustomFieldDefinition[]>([])
  const [newField, setNewField] = useState({ label: '', field_key: '', field_type: 'TEXT' })
  const [showFieldForm, setShowFieldForm] = useState(false)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [systemStatus, setSystemStatus] = useState<Record<string, unknown> | null>(null)

  useEffect(() => {
    Promise.all([
      refreshTheme(),
      settingsApi.features(),
      settingsApi.dashboardLayout(),
      settingsApi.customFields(),
      settingsApi.systemStatus().catch(() => null),
    ]).then(([, featRes, layoutRes, fieldsRes, statusRes]) => {
      setFeatures(featRes.data.results || [])
      setWidgets(layoutRes.data.layout.widgets)
      const names: Record<string, string> = {}
      layoutRes.data.available_widgets.forEach((w) => { names[w.code] = w.name })
      setWidgetNames(names)
      setCustomFields(fieldsRes.data.results || [])
      if (statusRes) setSystemStatus(statusRes.data)
    }).finally(() => setLoading(false))
  }, [refreshTheme])

  const handleThemeChange = (key: keyof ThemeConfig, value: string) => {
    updateTheme({ [key]: value })
  }

  const saveTheme = async () => {
    setSaving(true)
    setMessage('')
    setError('')
    try {
      const { data } = await settingsApi.updateTheme(theme)
      applyTheme(data)
      setMessage('Theme saved. Changes are now live on the dashboard and sidebar.')
    } catch (err: unknown) {
      const detail = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(detail || 'Failed to save theme.')
      await refreshTheme()
    } finally {
      setSaving(false)
    }
  }

  const toggleFeature = async (feature: FeatureFlag) => {
    setMessage('')
    try {
      await settingsApi.updateFeature(feature.id, { is_enabled: !feature.is_enabled })
      setFeatures((prev) => prev.map((f) => (f.id === feature.id ? { ...f, is_enabled: !f.is_enabled } : f)))
      setMessage(`${feature.name} updated.`)
    } catch {
      setMessage(`Could not update ${feature.name}. Check dependencies.`)
    }
  }

  const toggleWidget = (code: string) => {
    setWidgets((prev) => prev.map((w) => (w.code === code ? { ...w, visible: !w.visible } : w)))
  }

  const saveLayout = async () => {
    setSaving(true)
    setMessage('')
    try {
      await settingsApi.updateDashboardLayout({ widgets })
      setMessage('Dashboard layout saved.')
    } catch {
      setMessage('Failed to save layout.')
    } finally {
      setSaving(false)
    }
  }

  const addCustomField = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!newField.label.trim()) {
      setError('Field label is required.')
      return
    }
    const field_key = newField.field_key.trim() || newField.label.toLowerCase().replace(/\s+/g, '_').replace(/[^a-z0-9_]/g, '')
    setMessage('')
    setError('')
    try {
      const { data } = await settingsApi.createCustomField({
        entity_type: 'device',
        field_key,
        label: newField.label.trim(),
        field_type: newField.field_type,
      })
      setCustomFields((prev) => [...prev, data])
      setNewField({ label: '', field_key: '', field_type: 'TEXT' })
      setShowFieldForm(false)
      setMessage('Custom field added.')
    } catch (err: unknown) {
      const data = (err as { response?: { data?: Record<string, string[] | string> } })?.response?.data
      if (data && typeof data === 'object') {
        const parts = Object.entries(data).flatMap(([k, v]) =>
          Array.isArray(v) ? v.map((m) => `${k}: ${m}`) : [`${k}: ${v}`]
        )
        setError(parts.join(' ') || 'Failed to add custom field.')
      } else {
        setError('Failed to add custom field.')
      }
    }
  }

  const removeCustomField = async (field: CustomFieldDefinition) => {
    if (!window.confirm(`Delete custom field "${field.label}"?`)) return
    setMessage('')
    setError('')
    try {
      await settingsApi.deleteCustomField(field.id)
      setCustomFields((prev) => prev.filter((f) => f.id !== field.id))
      setMessage('Custom field deleted.')
    } catch {
      setError('Failed to delete custom field.')
    }
  }

  if (loading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
      </div>
    )
  }

  const tabs: { id: Tab; label: string; icon: React.ElementType }[] = [
    { id: 'theme', label: 'Theme', icon: Palette },
    { id: 'features', label: 'Features', icon: Flag },
    { id: 'dashboard', label: 'Dashboard', icon: LayoutGrid },
    { id: 'fields', label: 'Custom Fields', icon: FormInput },
    { id: 'system', label: 'System', icon: Server },
  ]

  return (
    <div>
      <h1 className="mb-2 text-2xl font-bold">Settings</h1>
      <p className="mb-6 text-slate-500">Configure branding, features, dashboard layout, and custom fields</p>

      {message && (
        <div className="mb-4 rounded-lg border border-blue-200 bg-blue-50 px-4 py-2 text-sm text-blue-800">
          {message}
        </div>
      )}
      {error && (
        <div className="mb-4 rounded-lg border border-red-200 bg-red-50 px-4 py-2 text-sm text-red-800">
          {error}
        </div>
      )}

      <div className="mb-6 flex flex-wrap gap-2 border-b border-slate-200 pb-4">
        {tabs.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            onClick={() => setTab(id)}
            className={`inline-flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium ${
              tab === id ? 'text-white' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
            }`}
            style={tab === id ? { backgroundColor: 'var(--hitms-primary, #2563eb)' } : undefined}
          >
            <Icon size={16} /> {label}
          </button>
        ))}
      </div>

      {tab === 'theme' && (
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="space-y-4 rounded-xl border bg-white p-6 shadow-sm">
            <p className="text-sm text-slate-500">
              Edits preview instantly in the sidebar and dashboard. Click Save Theme to persist.
            </p>
            {[
              ['hospital_name', 'Hospital Name', 'text'],
              ['system_name', 'System Name', 'text'],
              ['dashboard_title', 'Dashboard Title', 'text'],
              ['primary_color', 'Primary Color', 'color'],
              ['secondary_color', 'Secondary Color', 'color'],
              ['footer_text', 'Footer Text', 'text'],
            ].map(([key, label, inputType]) => (
              <label key={key} className="block">
                <span className="text-sm text-slate-600">{label}</span>
                <div className="mt-1 flex gap-2">
                  {inputType === 'color' && (
                    <input
                      type="color"
                      className="h-10 w-14 cursor-pointer rounded border"
                      value={theme[key as keyof ThemeConfig] as string}
                      onChange={(e) => handleThemeChange(key as keyof ThemeConfig, e.target.value)}
                    />
                  )}
                  <input
                    className="w-full rounded-lg border px-3 py-2 text-sm"
                    type={inputType === 'color' ? 'text' : 'text'}
                    value={theme[key as keyof ThemeConfig] as string}
                    onChange={(e) => handleThemeChange(key as keyof ThemeConfig, e.target.value)}
                  />
                </div>
              </label>
            ))}
            <button
              onClick={saveTheme}
              disabled={saving}
              className="inline-flex items-center gap-2 rounded-lg px-4 py-2 text-sm text-white hover:opacity-90 disabled:opacity-50"
              style={{ backgroundColor: 'var(--hitms-primary, #2563eb)' }}
            >
              <Save size={16} /> Save Theme
            </button>
          </div>

          <div className="space-y-4">
            <div className="rounded-xl border bg-white p-6 shadow-sm">
              <h3 className="mb-3 text-sm font-semibold text-slate-700">Live preview</h3>
              <div
                className="mb-4 rounded-lg p-4 text-white"
                style={{ backgroundColor: theme.primary_color }}
              >
                <p className="text-lg font-bold">{theme.system_name}</p>
                <p className="text-xs opacity-80">{theme.hospital_name}</p>
              </div>
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-4">
                <p className="text-xs uppercase tracking-wide text-slate-400">Dashboard heading</p>
                <p className="mt-1 text-xl font-bold text-slate-900">{theme.dashboard_title}</p>
                <p className="mt-2 text-sm text-slate-500">Real-time IT infrastructure overview</p>
              </div>
              {theme.footer_text && (
                <p className="mt-4 text-center text-xs text-slate-400">{theme.footer_text}</p>
              )}
            </div>
            <p className="text-xs text-slate-500">
              Open the Dashboard tab in the sidebar to see the saved title and colors applied across the app.
            </p>
          </div>
        </div>
      )}

      {tab === 'features' && (
        <div className="space-y-3">
          {features.map((f) => (
            <div key={f.id} className="flex items-center justify-between rounded-xl border bg-white p-4 shadow-sm">
              <div>
                <p className="font-medium">{f.name}</p>
                <p className="text-sm text-slate-500">{f.description || f.code}</p>
                {f.is_core && <span className="text-xs text-orange-600">Core module</span>}
              </div>
              <button
                onClick={() => toggleFeature(f)}
                className={`rounded-full px-3 py-1 text-xs font-medium ${
                  f.is_enabled ? 'bg-green-100 text-green-700' : 'bg-slate-100 text-slate-600'
                }`}
              >
                {f.is_enabled ? 'Enabled' : 'Disabled'}
              </button>
            </div>
          ))}
        </div>
      )}

      {tab === 'dashboard' && (
        <div className="max-w-xl space-y-3">
          <p className="text-sm text-slate-500">Choose which widgets appear on the dashboard.</p>
          {widgets.map((w) => (
            <label key={w.code} className="flex items-center justify-between rounded-xl border bg-white p-4 shadow-sm">
              <span>{widgetNames[w.code] || w.code}</span>
              <input type="checkbox" checked={w.visible} onChange={() => toggleWidget(w.code)} />
            </label>
          ))}
          <button
            onClick={saveLayout}
            disabled={saving}
            className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm text-white hover:bg-blue-700"
          >
            <Save size={16} /> Save Layout
          </button>
        </div>
      )}

      {tab === 'fields' && (
        <div>
          {!showFieldForm ? (
            <button
              onClick={() => { setShowFieldForm(true); setError('') }}
              className="mb-4 rounded-lg border px-4 py-2 text-sm hover:bg-slate-50"
            >
              Add Custom Field
            </button>
          ) : (
            <form onSubmit={addCustomField} className="mb-4 max-w-md space-y-3 rounded-xl border bg-white p-4 shadow-sm">
              <label className="block">
                <span className="text-sm text-slate-600">Label</span>
                <input
                  className="mt-1 w-full rounded-lg border px-3 py-2 text-sm"
                  value={newField.label}
                  onChange={(e) => {
                    const label = e.target.value
                    setNewField({
                      label,
                      field_key: label.toLowerCase().replace(/\s+/g, '_').replace(/[^a-z0-9_]/g, ''),
                      field_type: newField.field_type,
                    })
                  }}
                  placeholder="e.g. Asset Tag"
                  required
                />
              </label>
              <label className="block">
                <span className="text-sm text-slate-600">Field Key</span>
                <input
                  className="mt-1 w-full rounded-lg border px-3 py-2 text-sm font-mono"
                  value={newField.field_key}
                  onChange={(e) => setNewField({ ...newField, field_key: e.target.value })}
                  placeholder="asset_tag"
                  required
                />
              </label>
              <label className="block">
                <span className="text-sm text-slate-600">Type</span>
                <select
                  className="mt-1 w-full rounded-lg border px-3 py-2 text-sm"
                  value={newField.field_type}
                  onChange={(e) => setNewField({ ...newField, field_type: e.target.value })}
                >
                  {['TEXT', 'NUMBER', 'DATE', 'DROPDOWN', 'CHECKBOX', 'EMAIL', 'URL', 'TEXTAREA'].map((t) => (
                    <option key={t} value={t}>{t}</option>
                  ))}
                </select>
              </label>
              <div className="flex gap-2">
                <button
                  type="submit"
                  className="rounded-lg px-4 py-2 text-sm text-white"
                  style={{ backgroundColor: 'var(--hitms-primary, #2563eb)' }}
                >
                  Save Field
                </button>
                <button
                  type="button"
                  onClick={() => { setShowFieldForm(false); setNewField({ label: '', field_key: '', field_type: 'TEXT' }) }}
                  className="rounded-lg border px-4 py-2 text-sm hover:bg-slate-50"
                >
                  Cancel
                </button>
              </div>
            </form>
          )}
          <div className="space-y-2">
            {customFields.length === 0 ? (
              <p className="text-sm text-slate-500">No custom fields defined.</p>
            ) : (
              customFields.map((f) => (
                <div key={f.id} className="flex items-center justify-between rounded-lg border bg-white px-4 py-3">
                  <div>
                    <p className="font-medium">{f.label}</p>
                    <p className="text-xs text-slate-500">{f.field_key} · {f.field_type}</p>
                  </div>
                  <button
                    onClick={() => removeCustomField(f)}
                    className="rounded-lg p-2 text-red-600 hover:bg-red-50"
                    title="Delete field"
                  >
                    <Trash2 size={16} />
                  </button>
                </div>
              ))
            )}
          </div>
        </div>
      )}

      {tab === 'system' && systemStatus && (
        <div className="space-y-6">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {Object.entries((systemStatus.counts as Record<string, number>) || {}).map(([key, value]) => (
              <div key={key} className="rounded-xl border bg-white p-4 shadow-sm">
                <p className="text-sm capitalize text-slate-500">{key.replace(/_/g, ' ')}</p>
                <p className="text-2xl font-bold">{value}</p>
              </div>
            ))}
          </div>
          <div className="rounded-xl border bg-white p-6 shadow-sm">
            <h3 className="mb-3 font-semibold">Service Health</h3>
            <div className="flex gap-4 text-sm">
              <span>Database: {(systemStatus.health as Record<string, string>)?.database}</span>
              <span>Redis: {(systemStatus.health as Record<string, string>)?.redis}</span>
            </div>
            <p className="mt-3 text-sm text-slate-500">
              Scheduled tasks: {((systemStatus.scheduled_tasks as string[]) || []).join(', ')}
            </p>
          </div>
        </div>
      )}
    </div>
  )
}
