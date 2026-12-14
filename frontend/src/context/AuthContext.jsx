import { createContext, useCallback, useEffect, useState } from 'react'
import * as authService from '../services/authService.js'
import { REFRESH_STORAGE_KEY, TOKEN_STORAGE_KEY, USER_STORAGE_KEY } from '../utils/constants.js'

export const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem(USER_STORAGE_KEY)
      return saved ? JSON.parse(saved) : null
    } catch {
      return null
    }
  })
  const [loading, setLoading] = useState(Boolean(localStorage.getItem(TOKEN_STORAGE_KEY)))

  const persistSession = useCallback((tokenData) => {
    localStorage.setItem(TOKEN_STORAGE_KEY, tokenData.access_token)
    if (tokenData.refresh_token) {
      localStorage.setItem(REFRESH_STORAGE_KEY, tokenData.refresh_token)
    }
    localStorage.setItem(USER_STORAGE_KEY, JSON.stringify(tokenData.user))
    setUser(tokenData.user)
  }, [])

  const logout = useCallback(() => {
    localStorage.removeItem(TOKEN_STORAGE_KEY)
    localStorage.removeItem(REFRESH_STORAGE_KEY)
    localStorage.removeItem(USER_STORAGE_KEY)
    setUser(null)
  }, [])

  useEffect(() => {
    const token = localStorage.getItem(TOKEN_STORAGE_KEY)
    if (!token) {
      setLoading(false)
      return
    }
    let active = true
    authService
      .getCurrentUser()
      .then((me) => {
        if (!active) return
        setUser(me)
        localStorage.setItem(USER_STORAGE_KEY, JSON.stringify(me))
      })
      .catch(() => {
        if (active) logout()
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [logout])

  const login = async (credentials) => {
    const data = await authService.loginUser(credentials)
    persistSession(data)
    return data.user
  }

  const register = async (payload) => {
    const data = await authService.registerUser(payload)
    persistSession(data)
    return data.user
  }

  const refreshWishlist = async () => {
    const me = await authService.getCurrentUser()
    setUser(me)
    localStorage.setItem(USER_STORAGE_KEY, JSON.stringify(me))
    return me
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        isAuthenticated: Boolean(user),
        isAdmin: user?.role === 'admin',
        login,
        register,
        logout,
        refreshWishlist,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}
