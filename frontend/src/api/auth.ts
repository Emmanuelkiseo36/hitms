import api from './client'
import type { User } from '../types'

export interface RegisterPayload {
  username: string
  email: string
  password: string
  password_confirm: string
  first_name: string
  last_name: string
  job_title?: string
  phone?: string
}

export const authApi = {
  login: async (username: string, password: string) => {
    const { data } = await api.post<{ token: string; user: User }>('/auth/login/', {
      username,
      password,
    })
    return data
  },
  register: async (payload: RegisterPayload) => {
    const { data } = await api.post<{ token: string; user: User; message: string }>(
      '/auth/register/',
      payload,
    )
    return data
  },
  logout: () => api.post('/auth/logout/'),
  me: () => api.get<User>('/auth/me/'),
  changePassword: (current_password: string, new_password: string) =>
    api.post('/auth/change-password/', { current_password, new_password }),
  requestPasswordReset: (identifier: string) =>
    api.post<{ message: string; reset_token?: string; expires_in_minutes?: number }>(
      '/auth/password-reset/',
      { identifier },
    ),
  confirmPasswordReset: (token: string, new_password: string, password_confirm: string) =>
    api.post('/auth/password-reset/confirm/', { token, new_password, password_confirm }),
}
