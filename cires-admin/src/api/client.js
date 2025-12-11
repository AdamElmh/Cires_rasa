import axios from 'axios'

export const api = axios.create({
  baseURL: '/api',
  timeout: 15000,
  withCredentials: true, // send cookies for session-based auth
})

// Optional: tiny helper to unwrap responses
export const getJson = async (p) => (await p).data

// Redirect to /login on 401
api.interceptors.response.use(
  r => r,
  err => {
    if (err?.response?.status === 401 && typeof window !== 'undefined') {
      const onLogin = !window.location.pathname.startsWith('/login')
      if (onLogin) window.location.href = '/login'
    }
    return Promise.reject(err)
  }
)
