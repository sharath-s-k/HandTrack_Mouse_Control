import { create } from 'zustand'
import api from '../services/api'

// Simple localStorage persistence
const persist = (config) => (set, get, api) => {
  const stored = localStorage.getItem('auth-storage')
  if (stored) {
    try {
      const parsed = JSON.parse(stored)
      set(parsed)
    } catch (e) {
      console.error('Error loading auth from storage:', e)
    }
  }
  
  return config(
    (...args) => {
      set(...args)
      const state = get()
      localStorage.setItem('auth-storage', JSON.stringify({
        token: state.token,
        user: state.user,
        isAuthenticated: state.isAuthenticated
      }))
    },
    get,
    api
  )
}

export const useAuthStore = create(
  persist(
    (set) => ({
      user: null,
      token: null,
      isAuthenticated: false,
      
      login: async (username, password) => {
        try {
          const response = await api.post('/auth/login', null, {
            params: { username, password }
          })
          const { access_token } = response.data
          set({ token: access_token, isAuthenticated: true })
          
          // Fetch user info
          const userResponse = await api.get('/auth/me', {
            headers: { Authorization: `Bearer ${access_token}` }
          })
          set({ user: userResponse.data })
          
          return { success: true }
        } catch (error) {
          return { 
            success: false, 
            error: error.response?.data?.error || 'Login failed' 
          }
        }
      },
      
      register: async (userData) => {
        try {
          await api.post('/auth/register', userData)
          return { success: true }
        } catch (error) {
          return { 
            success: false, 
            error: error.response?.data?.error || 'Registration failed' 
          }
        }
      },
      
      logout: () => {
        set({ user: null, token: null, isAuthenticated: false })
      },
      
      setUser: (user) => set({ user }),
      setToken: (token) => set({ token, isAuthenticated: !!token }),
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({ 
        token: state.token, 
        user: state.user,
        isAuthenticated: state.isAuthenticated 
      }),
    }
  )
)

