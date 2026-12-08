import axios from 'axios'
import router from '@/router'
import { clearSession, session } from '@/session'

// One client for the whole app; set VITE_API_URL to point at another API.
const api = axios.create({ baseURL: import.meta.env.VITE_API_URL || 'http://localhost:5000' })

api.interceptors.request.use((config) => {
  const { token } = session()
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use(
  (res) => res,
  (error) => {
    const status = error.response?.status
    if ((status === 401 || status === 422) && session().token) {
      clearSession()
      router.push({ name: 'login', query: { expired: '1' } })
    }
    return Promise.reject(error)
  },
)

export function errorMessage(err, fallback = 'Something went wrong. Try again.') {
  return err?.response?.data?.message || (err?.response ? fallback : 'Cannot reach the server. Is the API running on port 5000?')
}

export default api
