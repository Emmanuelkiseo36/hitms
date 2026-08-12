import api from './client'

export interface ThemeConfig {
  hospital_name: string
  system_name: string
  logo_url: string
  favicon_url: string
  primary_color: string
  secondary_color: string
  dark_mode_default: boolean
  sidebar_style: string
  dashboard_title: string
  footer_text: string
}

export interface FeatureFlag {
  id: number
  code: string
  name: string
  description: string
  is_enabled: boolean
  is_core: boolean
  dependents: string[]
}

export interface WidgetDefinition {
  id: number
  code: string
  name: string
  description: string
  category: string
  min_columns: number
}

export interface WidgetPlacement {
  code: string
  visible: boolean
  order: number
  column: number
}

export interface PageLayout {
  page_key: string
  title: string
  widgets: WidgetPlacement[]
  is_published: boolean
  updated_at: string
}

export interface CustomFieldDefinition {
  id: number
  entity_type: string
  field_key: string
  label: string
  field_type: string
  options: string[]
  is_required: boolean
  is_visible: boolean
  display_order: number
}

export const settingsApi = {
  overview: () => api.get('/settings/overview/'),
  systemStatus: () => api.get('/system/status/'),
  theme: () => api.get<ThemeConfig>('/theme/'),
  updateTheme: (data: Partial<ThemeConfig>) => api.put<ThemeConfig>('/theme/', data),
  features: () => api.get<{ results: FeatureFlag[] }>('/features/'),
  updateFeature: (id: number, data: Partial<FeatureFlag>) => api.patch(`/features/${id}/`, data),
  enabledFeatures: () => api.get<{ code: string; name: string }[]>('/features/enabled/'),
  dashboardLayout: () => api.get<{ layout: PageLayout; available_widgets: WidgetDefinition[] }>('/layouts/dashboard/'),
  updateDashboardLayout: (data: { title?: string; widgets: WidgetPlacement[] }) =>
    api.put<PageLayout>('/layouts/dashboard/', data),
  customFields: () => api.get<{ results: CustomFieldDefinition[] }>('/custom-fields/'),
  createCustomField: (data: Partial<CustomFieldDefinition>) => api.post('/custom-fields/', data),
  deleteCustomField: (id: number) => api.delete(`/custom-fields/${id}/`),
}
