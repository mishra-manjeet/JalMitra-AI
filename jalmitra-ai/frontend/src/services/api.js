import axios from 'axios'

const configuredBaseUrl = import.meta.env.VITE_API_URL?.trim()
const normalizedBaseUrl = configuredBaseUrl?.replace(/\/+$/, '')
const baseURL = normalizedBaseUrl
  ? normalizedBaseUrl.endsWith('/api')
    ? normalizedBaseUrl
    : `${normalizedBaseUrl}/api`
  : '/api'

const api = axios.create({ baseURL, timeout: 10000 })

export default api
