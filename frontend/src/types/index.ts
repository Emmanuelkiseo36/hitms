export interface User {
  id: number
  username: string
  email: string
  first_name: string
  last_name: string
  role: number | null
  role_name: string
  role_code: string
  department: number | null
  department_name: string
  permissions: string[]
  must_change_password: boolean
}

export interface Department {
  id: number
  name: string
  code: string
  description: string
  is_active: boolean
}

export interface Building {
  id: number
  name: string
  code: string
}

export interface Floor {
  id: number
  building: number
  building_name: string
  name: string
  level_number: number
}

export interface Room {
  id: number
  floor: number
  floor_name: string
  building_name: string
  name: string
  room_number: string
}

export interface DeviceType {
  id: number
  name: string
  code: string
  asset_prefix: string
  is_active: boolean
}

export interface Device {
  id: number
  asset_id: string
  name: string
  device_type: number
  device_type_name?: string
  manufacturer?: string
  model?: string
  serial_number?: string
  description?: string
  ip_address?: string
  mac_address?: string
  hostname?: string
  network_segment?: string
  monitoring_protocol?: string
  department?: number | null
  department_name?: string
  building?: number | null
  building_name?: string
  floor?: number | null
  floor_name?: string
  room?: number | null
  room_name?: string
  assigned_user?: number | null
  purchase_date?: string | null
  purchase_price?: string | null
  supplier?: number | null
  warranty_start?: string | null
  warranty_expiry?: string | null
  status: string
  condition?: string
  criticality?: string
  lifecycle_status?: string
  monitoring_enabled: boolean
  monitoring_interval?: number
  is_demo?: boolean
  last_seen_at?: string | null
  created_at?: string
}

export interface PaginatedResponse<T> {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

export interface DuplicateWarning {
  field: string
  message: string
  severity: 'error' | 'warning'
}

export interface ThemeConfig {
  hospital_name: string
  system_name: string
  primary_color: string
  secondary_color: string
  dashboard_title: string
}
