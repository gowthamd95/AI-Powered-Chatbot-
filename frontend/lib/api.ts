/**
 * API client for backend communication.
 * Handles all HTTP requests to the FastAPI backend.
 */

import axios, { AxiosInstance, AxiosError } from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

class ApiClient {
  private client: AxiosInstance

  constructor() {
    this.client = axios.create({
      baseURL: API_URL,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    // Add request interceptor to include auth token
    this.client.interceptors.request.use((config) => {
      const token = this.getToken()
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
      }
      return config
    })

    // Add response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError) => {
        if (error.response?.status === 401) {
          const token = this.getToken()
          // Only redirect if we had a token (meaning it was invalid/expired)
          // If no token, don't redirect - user just needs to sign in
          if (token) {
            // Token expired or invalid - clear it
            this.clearToken()
            // Only redirect if not already on the home page to avoid loops
            if (window.location.pathname !== '/') {
              window.location.href = '/'
            }
          }
          // Don't redirect if no token - user needs to authenticate first
        }
        return Promise.reject(error)
      }
    )
  }

  private getToken(): string | null {
    if (typeof window === 'undefined') return null
    return localStorage.getItem('auth_token')
  }

  clearToken(): void {
    if (typeof window !== 'undefined') {
      localStorage.removeItem('auth_token')
    }
  }

  setToken(token: string): void {
    if (typeof window !== 'undefined') {
      localStorage.setItem('auth_token', token)
    }
  }

  // Auth endpoints
  async createAnonymousUser() {
    const response = await this.client.post('/api/auth/anonymous')
    return response.data
  }

  async register(username: string, email: string, password: string) {
    const response = await this.client.post('/api/auth/register', {
      username,
      email,
      password,
    })
    return response.data
  }

  async login(email: string, password: string) {
    const response = await this.client.post('/api/auth/login', {
      email,
      password,
    })
    return response.data
  }

  async getCurrentUser() {
    const response = await this.client.get('/api/auth/me')
    return response.data
  }

  // Chat endpoints
  async sendMessage(message: string, conversationId?: string) {
    const response = await this.client.post('/api/chat/', {
      message,
      conversation_id: conversationId,
    })
    return response.data
  }

  async getConversations() {
    const response = await this.client.get('/api/chat/conversations')
    return response.data
  }

  async getConversation(conversationId: string) {
    const response = await this.client.get(`/api/chat/conversations/${conversationId}`)
    return response.data
  }

  async deleteConversation(conversationId: string) {
    const response = await this.client.delete(`/api/chat/conversations/${conversationId}`)
    return response.data
  }
}

export const apiClient = new ApiClient()



