import { create } from 'zustand'
import api from '../services/api.js'

export const useAuthStore = create((set) => ({
  isAuthenticated: false,
  hydrating: true,
  loading: false,
  error: '',
  checkSession: async () => {
    try {
      const { data } = await api.get('/api/auth/session')
      set({ isAuthenticated: Boolean(data.authenticated), hydrating: false })
    } catch {
      set({ isAuthenticated: false, hydrating: false })
    }
  },
  login: async (email, password) => {
    set({ loading: true, error: '' })
    try {
      await api.post('/api/auth/token', { email, password })
      set({ isAuthenticated: true, loading: false, error: '', hydrating: false })
      return true
    } catch (error) {
      set({
        loading: false,
        error: error.response?.data?.detail || 'Unable to sign in. Check your credentials.',
      })
      return false
    }
  },
  logout: async () => {
    try {
      await api.post('/api/auth/logout')
    } finally {
      set({ isAuthenticated: false, error: '', hydrating: false })
    }
  },
}))

if (typeof window !== 'undefined') {
  window.addEventListener('ask-title:auth-expired', () => {
    useAuthStore.setState({ isAuthenticated: false, hydrating: false })
  })
}
