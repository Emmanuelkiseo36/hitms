import { createContext, useCallback, useContext, useEffect, useState, ReactNode } from 'react'
import { settingsApi, type ThemeConfig } from '../api/settings'

const THEME_STORAGE_KEY = 'hitms_theme'

export const DEFAULT_THEME: ThemeConfig = {
  hospital_name: 'Hospital',
  system_name: 'HITMS',
  logo_url: '',
  favicon_url: '',
  primary_color: '#1e40af',
  secondary_color: '#0891b2',
  dark_mode_default: false,
  sidebar_style: 'default',
  dashboard_title: 'Hospital IT Infrastructure',
  footer_text: '',
}

interface ThemeContextType {
  theme: ThemeConfig
  refreshTheme: () => Promise<void>
  applyTheme: (config: ThemeConfig) => void
  updateTheme: (changes: Partial<ThemeConfig>) => void
}

const ThemeContext = createContext<ThemeContextType | null>(null)

function loadCachedTheme(): ThemeConfig | null {
  try {
    const raw = localStorage.getItem(THEME_STORAGE_KEY)
    return raw ? (JSON.parse(raw) as ThemeConfig) : null
  } catch {
    return null
  }
}

function applyThemeToDocument(config: ThemeConfig) {
  const root = document.documentElement
  root.style.setProperty('--hitms-primary', config.primary_color || DEFAULT_THEME.primary_color)
  root.style.setProperty('--hitms-secondary', config.secondary_color || DEFAULT_THEME.secondary_color)
  document.title = `${config.system_name || DEFAULT_THEME.system_name} — Hospital IT Monitoring`
}

function persistTheme(config: ThemeConfig) {
  localStorage.setItem(THEME_STORAGE_KEY, JSON.stringify(config))
}

export function ThemeProvider({ children }: { children: ReactNode }) {
  const [theme, setTheme] = useState<ThemeConfig>(() => {
    const cached = loadCachedTheme()
    return cached || DEFAULT_THEME
  })

  const applyTheme = useCallback((config: ThemeConfig) => {
    const merged = { ...DEFAULT_THEME, ...config }
    setTheme(merged)
    applyThemeToDocument(merged)
    persistTheme(merged)
  }, [])

  const updateTheme = useCallback((changes: Partial<ThemeConfig>) => {
    setTheme((prev) => {
      const next = { ...prev, ...changes }
      applyThemeToDocument(next)
      persistTheme(next)
      return next
    })
  }, [])

  const refreshTheme = useCallback(async () => {
    const token = localStorage.getItem('hitms_token')
    if (!token) {
      const cached = loadCachedTheme()
      if (cached) applyTheme(cached)
      return
    }
    try {
      const { data } = await settingsApi.theme()
      applyTheme(data)
    } catch {
      const cached = loadCachedTheme()
      if (cached) applyTheme(cached)
    }
  }, [applyTheme])

  useEffect(() => {
    applyThemeToDocument(theme)
  }, [theme])

  useEffect(() => {
    refreshTheme()
  }, [refreshTheme])

  return (
    <ThemeContext.Provider value={{ theme, refreshTheme, applyTheme, updateTheme }}>
      {children}
    </ThemeContext.Provider>
  )
}

export function useTheme() {
  const ctx = useContext(ThemeContext)
  if (!ctx) throw new Error('useTheme must be used within ThemeProvider')
  return ctx
}
