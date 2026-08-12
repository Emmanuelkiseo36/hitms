import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { AuthProvider } from './auth/AuthContext'
import { ThemeProvider } from './theme/ThemeContext'
import ProtectedRoute from './auth/ProtectedRoute'
import AppLayout from './components/layout/AppLayout'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import ForgotPasswordPage from './pages/ForgotPasswordPage'
import ResetPasswordPage from './pages/ResetPasswordPage'
import DashboardPage from './pages/DashboardPage'
import DevicesPage from './pages/DevicesPage'
import DeviceDetailPage from './pages/DeviceDetailPage'
import RegisterDevicePage from './pages/RegisterDevicePage'
import DepartmentsPage from './pages/DepartmentsPage'
import LocationsPage from './pages/LocationsPage'
import AgentsPage from './pages/AgentsPage'
import AlertsPage from './pages/AlertsPage'
import TicketsPage from './pages/TicketsPage'
import CreateTicketPage from './pages/CreateTicketPage'
import TicketDetailPage from './pages/TicketDetailPage'
import MaintenanceSchedulesPage from './pages/MaintenanceSchedulesPage'
import AuditLogsPage from './pages/AuditLogsPage'
import DiscoveryPage from './pages/DiscoveryPage'
import ReportsPage from './pages/ReportsPage'
import AnalyticsPage from './pages/AnalyticsPage'
import SnmpMonitoringPage from './pages/SnmpMonitoringPage'
import SettingsPage from './pages/SettingsPage'
import ChangePasswordPage from './pages/ChangePasswordPage'

export default function App() {
  return (
    <AuthProvider>
      <ThemeProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/forgot-password" element={<ForgotPasswordPage />} />
          <Route path="/reset-password" element={<ResetPasswordPage />} />
          <Route element={<ProtectedRoute />}>
            <Route path="/change-password" element={<ChangePasswordPage />} />
            <Route element={<AppLayout />}>
              <Route path="/dashboard" element={<DashboardPage />} />
              <Route path="/devices" element={<DevicesPage />} />
              <Route path="/devices/register" element={<RegisterDevicePage />} />
              <Route path="/devices/:id" element={<DeviceDetailPage />} />
              <Route path="/departments" element={<DepartmentsPage />} />
              <Route path="/locations" element={<LocationsPage />} />
              <Route path="/agents" element={<AgentsPage />} />
              <Route path="/alerts" element={<AlertsPage />} />
              <Route path="/tickets" element={<TicketsPage />} />
              <Route path="/tickets/create" element={<CreateTicketPage />} />
              <Route path="/tickets/:id" element={<TicketDetailPage />} />
              <Route path="/maintenance/schedules" element={<MaintenanceSchedulesPage />} />
              <Route path="/discovery" element={<DiscoveryPage />} />
              <Route path="/reports" element={<ReportsPage />} />
              <Route path="/analytics" element={<AnalyticsPage />} />
              <Route path="/monitoring/snmp" element={<SnmpMonitoringPage />} />
              <Route path="/audit-logs" element={<AuditLogsPage />} />
              <Route path="/settings" element={<SettingsPage />} />
              <Route path="/" element={<Navigate to="/dashboard" replace />} />
            </Route>
          </Route>
        </Routes>
      </BrowserRouter>
      </ThemeProvider>
    </AuthProvider>
  )
}
