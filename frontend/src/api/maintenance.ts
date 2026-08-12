import api from './client'
import type { PaginatedResponse } from '../types'

export interface MaintenanceTicket {
  id: number
  ticket_id: string
  title: string
  description?: string
  device: number | null
  device_name?: string
  device_asset_id?: string
  reporter_name?: string
  department_name?: string
  priority: string
  category: string
  status: string
  assigned_technician: number | null
  technician_name?: string
  created_at: string
  resolved_at?: string | null
  resolution_notes?: string
  history?: TicketHistory[]
}

export interface TicketHistory {
  id: number
  user_name: string
  action: string
  previous_status: string
  new_status: string
  notes: string
  created_at: string
}

export interface MaintenanceSchedule {
  id: number
  device: number
  device_name: string
  device_asset_id: string
  title: string
  description: string
  frequency: string
  next_due_date: string
  assigned_technician: number | null
  technician_name: string
  is_active: boolean
  is_overdue: boolean
}

export interface Notification {
  id: number
  notification_type: string
  title: string
  message: string
  is_read: boolean
  created_at: string
}

export const ticketsApi = {
  list: (params?: Record<string, string>) =>
    api.get<PaginatedResponse<MaintenanceTicket>>('/tickets/', { params }),
  get: (id: number) => api.get<MaintenanceTicket>(`/tickets/${id}/`),
  create: (data: Record<string, unknown>) => api.post<MaintenanceTicket>('/tickets/', data),
  assign: (id: number, assigned_technician: number) =>
    api.post(`/tickets/${id}/assign/`, { assigned_technician }),
  updateStatus: (id: number, status: string, resolution_notes?: string) =>
    api.post(`/tickets/${id}/update_status/`, { status, resolution_notes }),
  summary: () => api.get<{ open_count: number; overdue_schedules: number }>('/maintenance/summary/'),
}

export const schedulesApi = {
  list: () => api.get<PaginatedResponse<MaintenanceSchedule>>('/maintenance/schedules/'),
  create: (data: Record<string, unknown>) => api.post('/maintenance/schedules/', data),
}

export const notificationsApi = {
  list: () => api.get<PaginatedResponse<Notification>>('/notifications/'),
  unreadCount: () => api.get<{ unread_count: number }>('/notifications/unread_count/'),
  markRead: (id: number) => api.post(`/notifications/${id}/mark_read/`),
  markAllRead: () => api.post('/notifications/mark_all_read/'),
}

export const auditApi = {
  list: (params?: Record<string, string>) =>
    api.get<PaginatedResponse<{
      id: number
      username: string
      action: string
      resource: string
      resource_id: string
      ip_address: string
      timestamp: string
      details: string
    }>>('/audit-logs/', { params }),
}
