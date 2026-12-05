const API = '/api'

export async function request(path, options = {}) {
  const response = await fetch(`${API}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  })
  if (!response.ok) throw new Error(await response.text())
  return response.json()
}

export const farmerApi = {
  get: () => request('/farmer'),
  save: (farmer) => request('/farmer', { method: 'POST', body: JSON.stringify(farmer) }),
  update: (id, farmer) => request(`/farmer/${id}`, { method: 'PATCH', body: JSON.stringify(farmer) }),
  dashboard: (id) => request(`/dashboard/${id}`),
  calendar: (id) => request(`/calendar/${id}`),
  updateActivity: (id, body) => request(`/activities/${id}`, { method: 'PATCH', body: JSON.stringify(body) }),
  predictions: (id) => request(`/predictions/${id}`),
}
