import { useEffect } from 'react'
import { NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom'
import {
  LayoutDashboard,
  Monitor,
  Building2,
  MapPin,
  Bell,
  Wrench,
  FileText,
  Settings,
  LogOut,
  PlusCircle,
  Server,
  Shield,
  Search,
  BarChart3,
  Radio,
} from 'lucide-react'
import NotificationBell from '../NotificationBell'
import { useAuth } from '../../auth/AuthContext'
import { useTheme } from '../../theme/ThemeContext'

const navItems = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/devices', label: 'Devices', icon: Monitor },
  { to: '/devices/register', label: 'Register Device', icon: PlusCircle, permission: 'devices.create' },
  { to: '/departments', label: 'Departments', icon: Building2, permission: 'departments.manage' },
  { to: '/locations', label: 'Locations', icon: MapPin, permission: 'locations.manage' },
  { to: '/agents', label: 'Agents', icon: Server, permission: 'devices.view' },
  { to: '/alerts', label: 'Alerts', icon: Bell, permission: 'alerts.view' },
  { to: '/tickets', label: 'Maintenance', icon: Wrench, permission: 'maintenance.view' },
  { to: '/maintenance/schedules', label: 'Schedules', icon: Wrench, permission: 'maintenance.manage' },
  { to: '/discovery', label: 'Discovery', icon: Search, permission: 'devices.create' },
  { to: '/reports', label: 'Reports', icon: FileText, permission: 'reports.view' },
  { to: '/analytics', label: 'Analytics', icon: BarChart3, permission: 'reports.view' },
  { to: '/monitoring/snmp', label: 'SNMP', icon: Radio, permission: 'settings.manage' },
  { to: '/audit-logs', label: 'Audit Logs', icon: Shield, permission: 'audit.view' },
  { to: '/settings', label: 'Settings', icon: Settings, permission: 'settings.manage' },
]

export default function AppLayout() {
  const { user, logout, hasPermission } = useAuth()
  const { theme, refreshTheme } = useTheme()
  const navigate = useNavigate()
  const location = useLocation()

  useEffect(() => {
    refreshTheme()
  }, [refreshTheme])

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  const visibleNav = navItems.filter(
    (item) => !item.permission || hasPermission(item.permission)
  )

  const pageTitle = (() => {
    const path = location.pathname
    if (path === '/dashboard') return theme.dashboard_title
    if (path.startsWith('/devices/register')) return 'Register Device'
    if (path.startsWith('/devices/')) return 'Device Details'
    if (path === '/devices') return 'Devices'
    if (path === '/settings') return 'Settings'
    if (path === '/analytics') return 'Analytics'
    if (path === '/reports') return 'Reports'
    if (path === '/alerts') return 'Alerts'
    if (path === '/tickets') return 'Maintenance'
    if (path.startsWith('/tickets/')) return 'Ticket Details'
    const match = visibleNav.find((item) => path === item.to || path.startsWith(`${item.to}/`))
    return match?.label || theme.system_name
  })()

  return (
    <div className="flex min-h-screen">
      <aside
        className="fixed inset-y-0 left-0 z-30 flex w-64 flex-col text-white"
        style={{ backgroundColor: 'var(--hitms-primary, #1e293b)' }}
      >
        <div className="border-b border-white/10 px-6 py-5">
          <h1 className="text-lg font-bold tracking-tight">{theme.system_name}</h1>
          <p className="text-xs opacity-70">{theme.hospital_name}</p>
        </div>
        <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
          {visibleNav.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition-colors ${
                  isActive
                    ? 'bg-white/20 text-white'
                    : 'text-white/80 hover:bg-white/10 hover:text-white'
                }`
              }
            >
              <Icon size={18} />
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="border-t border-slate-700 px-4 py-4">
          <div className="mb-3 truncate text-sm">
            <p className="font-medium">{user?.first_name} {user?.last_name}</p>
            <p className="text-xs text-slate-400">{user?.role_name}</p>
          </div>
          <button
            onClick={handleLogout}
            className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm text-slate-300 hover:bg-slate-800 hover:text-white"
          >
            <LogOut size={16} />
            Logout
          </button>
        </div>
      </aside>

      <main className="ml-64 flex-1">
        <header className="sticky top-0 z-20 border-b border-slate-200 bg-white px-8 py-4">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold text-slate-800">
              {pageTitle}
            </h2>
            <NotificationBell />
          </div>
        </header>
        <div className="p-8">
          <Outlet />
        </div>
      </main>
    </div>
  )
}
