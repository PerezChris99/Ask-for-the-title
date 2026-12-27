import { useCallback, useEffect, useState } from 'react'
import api from '../services/api.js'

export function useCalls(page = 1, limit = 20) {
  const [data, setData] = useState({ items: [], page: 1, limit, total: 0, pages: 0 })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const refresh = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const response = await api.get('/api/calls', { params: { page, limit } })
      setData(response.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not load call records.')
    } finally {
      setLoading(false)
    }
  }, [page, limit])

  useEffect(() => { refresh() }, [refresh])
  return { ...data, loading, error, refresh }
}
