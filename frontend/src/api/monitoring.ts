import api from './client'
import type { PaginatedResponse } from '../types'

export interface MonitoringAgent {
  id: number
  agent_uuid: string
  status: string
  hostname: string
  os_name: string
  os_version: string
  ip_address: string
  mac_address: string
  agent_version: string
  cpu_info: string
  ram_total_mb: number | null
  storage_total_gb: number | null
  device: number | null
  device_asset_id: string
  device_name: string
  last_heartbeat_at: string | null
  created_at: string
}

export interface Alert {
  id: number
  alert_id: string
  device: number
  device_name: string
  device_asset_id: string
  title: string
  message: string
  severity: string
  status: string
  triggered_at: string
  acknowledged_at: string | null
  resolved_at: string | null
  metric_value: number | null
  resolution_notes?: string
}

export interface DeviceMetric {
  id: number
  recorded_at: string
  cpu_usage: number
  ram_percent: number
  disk_percent: number
  network_upload_bytes: number
  network_download_bytes: number
  uptime_seconds: number
}

export const monitoringApi = {
  agents: (status?: string) =>
    api.get<PaginatedResponse<MonitoringAgent>>('/agents/manage/', {
      params: status ? { status } : {},
    }),
  approveAgent: (id: number, data: Record<string, unknown>) =>
    api.post(`/agents/manage/${id}/approve/`, data),
  rejectAgent: (id: number, reason?: string) =>
    api.post(`/agents/manage/${id}/reject/`, { reason }),
  generateEnrollmentToken: (label?: string) =>
    api.post<{ token: string; expires_at: string }>('/enrollment-tokens/generate/', { label }),
  deviceMetrics: (deviceId: number, hours = 24) =>
    api.get<DeviceMetric[]>(`/devices/${deviceId}/metrics/`, { params: { hours } }),
}

export const alertsApi = {
  list: (params?: Record<string, string>) =>
    api.get<PaginatedResponse<Alert>>('/alerts/', { params }),
  get: (id: number) => api.get<Alert>(`/alerts/${id}/`),
  summary: () =>
    api.get<{ active_count: number; critical: number; high: number; medium: number; low: number }>(
      '/alerts/summary/'
    ),
  acknowledge: (id: number) => api.post(`/alerts/${id}/acknowledge/`),
  resolve: (id: number, resolution_notes?: string) =>
    api.post(`/alerts/${id}/resolve/`, { resolution_notes }),
}
