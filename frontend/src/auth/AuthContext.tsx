import { createContext, useContext, useEffect, useState, ReactNode } from 'react'
import { authApi } from '../api/auth'
import type { User } from '../types'

interface AuthContextType {
  user: User | null
  loading: boolean
  login: (username: string, password: string) => Promise<User>
  loginWithToken: (token: string, user: User) => void
  logout: () => Promise<void>
  hasPermission: (code: string) => boolean
}

const AuthContext = createContext<AuthContextType | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(() => {
    const stored = localStorage.getItem('hitms_user')
    return stored ? JSON.parse(stored) : null
  })
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const token = localStorage.getItem('hitms_token')
    if (token) {
      authApi.me()
        .then(({ data }) => {
          setUser(data)
          localStorage.setItem('hitms_user', JSON.stringify(data))
        })
        .catch(() => {
          localStorage.removeItem('hitms_token')
          localStorage.removeItem('hitms_user')
          setUser(null)
        })
        .finally(() => setLoading(false))
    } else {
      setLoading(false)
    }
  }, [])

  const login = async (username: string, password: string) => {
    const { token, user: userData } = await authApi.login(username, password)
    localStorage.setItem('hitms_token', token)
    localStorage.setItem('hitms_user', JSON.stringify(userData))
    setUser(userData)
    return userData
  }

  const loginWithToken = (token: string, userData: User) => {
    localStorage.setItem('hitms_token', token)
    localStorage.setItem('hitms_user', JSON.stringify(userData))
    setUser(userData)
  }

  const logout = async () => {
    try {
      await authApi.logout()
    } finally {
      localStorage.removeItem('hitms_token')
      localStorage.removeItem('hitms_user')
      setUser(null)
    }
  }

  const hasPermission = (code: string) => {
    if (!user) return false
    return user.permissions.includes(code)
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, loginWithToken, logout, hasPermission }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}
