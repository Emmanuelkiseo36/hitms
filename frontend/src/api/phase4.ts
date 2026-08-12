import api from './client'

export interface ReportSummary {
  total_devices: number
  online: number
  offline: number
  open_alerts: number
  open_tickets: number
  by_type: [string, number][]
}

export interface AnalyticsData {
  device_status: Record<string, number>
  devices_by_department: { department__name: string; count: number }[]
  devices_by_type: { device_type__name: string; count: number }[]
  metrics_24h: { avg_cpu: number; max_cpu: number; avg_ram: number; avg_disk: number }
  total_devices: number
  monitoring_enabled: number
  open_anomalies?: number
  active_predictions?: number
}

export interface MetricAnomaly {
  id: number
  device: number
  device_name: string
  asset_id: string
  metric_type: string
  detected_at: string
  observed_value: number
  expected_value: number
  deviation_score: number
  severity: string
  status: string
  message: string
}

export interface MaintenancePrediction {
  id: number
  device: number
  device_name: string
  asset_id: string
  predicted_issue: string
  confidence: number
  predicted_date: string
  basis: string
}

export interface SnmpCredential {
  id: number
  device: number
  device_name: string
  asset_id: string
  name: string
  version: string
  port: number
  is_active: boolean
  last_poll_at: string | null
  last_poll_status: string
}

export interface DiscoveryScan {
  id: number
  cidr: string
  status: string
  devices_found: number
  started_at: string | null
  completed_at: string | null
  created_at: string
}

export interface DiscoveredDevice {
  id: number
  scan: number
  ip_address: string
  hostname: string
  mac_address: string
  is_reachable: boolean
  detected_protocol: string
  review_status: string
  discovered_at: string
}

export const reportsApi = {
  summary: () => api.get<ReportSummary>('/reports/summary/'),
  export: (type: string, format: string) =>
    api.get('/reports/export/', { params: { type, export_format: format }, responseType: 'blob' }),
}

export const analyticsApi = {
  dashboard: () => api.get<AnalyticsData>('/analytics/dashboard/'),
  device: (id: number, days?: number) =>
    api.get(`/analytics/devices/${id}/`, { params: days ? { days } : {} }),
  anomalies: (status = 'OPEN') => api.get<MetricAnomaly[]>('/analytics/anomalies/', { params: { status } }),
  acknowledgeAnomaly: (id: number) => api.post(`/analytics/anomalies/${id}/acknowledge/`),
  predictions: () => api.get<MaintenancePrediction[]>('/analytics/predictions/'),
  runCycle: () => api.post('/analytics/cycle/'),
}

export const snmpApi = {
  credentials: () => api.get<{ results: SnmpCredential[] }>('/snmp/credentials/'),
  create: (data: { device: number; name: string; community: string; port?: number }) =>
    api.post('/snmp/credentials/', data),
  pollAll: () => api.post<{ polled: number; success: number; failed: number }>('/monitoring/snmp/poll/'),
  pollDevice: (deviceId: number) => api.post('/monitoring/snmp/poll/', { device_id: deviceId }),
}

export const discoveryApi = {
  scans: () => api.get<{ results: DiscoveryScan[] }>('/discovery/scans/'),
  startScan: (cidr: string) => api.post<DiscoveryScan>('/discovery/scans/start/', { cidr }),
  discovered: (scanId?: number) =>
    api.get<{ results: DiscoveredDevice[] }>('/discovery/devices/', {
      params: scanId ? { scan: scanId } : {},
    }),
  register: (id: number, device_type: number) =>
    api.post(`/discovery/devices/${id}/register/`, { device_type }),
  ignore: (id: number) => api.post(`/discovery/devices/${id}/ignore/`),
}

export const qrApi = {
  download: (deviceId: number) =>
    api.get(`/devices/${deviceId}/qr-code/`, { responseType: 'blob' }),
  scan: (qrIdentifier: string) => api.get(`/devices/scan/${qrIdentifier}/`),
}
