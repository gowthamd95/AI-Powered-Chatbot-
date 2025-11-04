'use client'

import React, { createContext, useContext, useState, useEffect, useCallback } from 'react'
import { apiClient } from '@/lib/api'

interface User {
  user_id: string
  username?: string
  email?: string
  is_anonymous: boolean
  created_at?: string
}

interface AuthContextType {
  user: User | null
  isLoading: boolean
  token: string | null
  login: (email: string, password: string) => Promise<void>
  register: (username: string, email: string, password: string) => Promise<void>
  logout: () => void
  initializeAnonymousUser: () => Promise<void>
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [token, setToken] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  // Initialize auth state from localStorage
  useEffect(() => {
    const storedToken = localStorage.getItem('auth_token')
    if (storedToken) {
      setToken(storedToken)
      apiClient.setToken(storedToken)
      // Try to fetch user info
      apiClient.getCurrentUser()
        .then((userData) => {
          setUser(userData)
          setIsLoading(false)
        })
        .catch(() => {
          // Token invalid, clear it
          localStorage.removeItem('auth_token')
          setToken(null)
          setIsLoading(false)
        })
    } else {
      setIsLoading(false)
    }
  }, [])

  const initializeAnonymousUser = useCallback(async () => {
    try {
      console.log('Initializing anonymous user...')
      const response = await apiClient.createAnonymousUser()
      const newToken = response.access_token
      if (!newToken) {
        throw new Error('No token received from server')
      }
      apiClient.setToken(newToken)
      setToken(newToken)
      localStorage.setItem('auth_token', newToken)
      
      // Fetch user info
      const userData = await apiClient.getCurrentUser()
      setUser(userData)
      console.log('Anonymous user initialized successfully:', userData)
    } catch (error: any) {
      console.error('Failed to initialize anonymous user:', error)
      console.error('Error details:', error?.response?.data || error?.message)
      // Don't set user if initialization fails - will retry on next render
    }
  }, [])

  const login = useCallback(async (email: string, password: string) => {
    const response = await apiClient.login(email, password)
    const newToken = response.access_token
    apiClient.setToken(newToken)
    setToken(newToken)
    
    const userData = await apiClient.getCurrentUser()
    setUser(userData)
  }, [])

  const register = useCallback(async (username: string, email: string, password: string) => {
    const response = await apiClient.register(username, email, password)
    const newToken = response.access_token
    apiClient.setToken(newToken)
    setToken(newToken)
    
    const userData = await apiClient.getCurrentUser()
    setUser(userData)
  }, [])

  const logout = useCallback(() => {
    localStorage.removeItem('auth_token')
    setToken(null)
    setUser(null)
    // Clear API client token
    apiClient.clearToken()
    // Optionally reinitialize anonymous user for seamless chat
    // User can start chatting immediately after logout
  }, [])

  return (
    <AuthContext.Provider
      value={{
        user,
        isLoading,
        token,
        login,
        register,
        logout,
        initializeAnonymousUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}



