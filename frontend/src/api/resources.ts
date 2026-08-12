import api from './client'
import type {
  Building,
  Department,
  Device,
  DeviceType,
  Floor,
  DuplicateWarning,
  PaginatedResponse,
  Room,
} from '../types'

export const devicesApi = {
  list: (params?: Record<string, string | number | boolean>) =>
    api.get<PaginatedResponse<Device>>('/devices/', { params }),
  get: (id: number) => api.get<Device>(`/devices/${id}/`),
  create: (data: Record<string, unknown>) => api.post<Device>('/devices/', data),
  update: (id: number, data: Record<string, unknown>) => api.put<Device>(`/devices/${id}/`, data),
  delete: (id: number) => api.delete(`/devices/${id}/`),
  retire: (id: number, reason?: string) => api.post(`/devices/${id}/retire/`, { reason }),
  generateAssetId: (device_type: number) =>
    api.post<{ asset_id: string }>('/devices/generate-asset-id/', { device_type }),
  checkDuplicate: (params: Record<string, string | number>) =>
    api.get<{ warnings: DuplicateWarning[]; has_duplicates: boolean }>(
      '/devices/check-duplicate/',
      { params }
    ),
}

export const deviceTypesApi = {
  list: () => api.get<PaginatedResponse<DeviceType>>('/device-types/'),
}

export const departmentsApi = {
  list: () => api.get<PaginatedResponse<Department>>('/departments/'),
  create: (data: Partial<Department>) => api.post<Department>('/departments/', data),
  update: (id: number, data: Partial<Department>) => api.put<Department>(`/departments/${id}/`, data),
}

export const locationsApi = {
  buildings: () => api.get<PaginatedResponse<Building>>('/buildings/'),
  floors: (building?: number) =>
    api.get<PaginatedResponse<Floor>>('/floors/', { params: building ? { building } : {} }),
  rooms: (floor?: number) =>
    api.get<PaginatedResponse<Room>>('/rooms/', { params: floor ? { floor } : {} }),
}

export const themeApi = {
  get: () => api.get('/theme/'),
}

export const healthApi = {
  check: () => api.get('/health/'),
}
