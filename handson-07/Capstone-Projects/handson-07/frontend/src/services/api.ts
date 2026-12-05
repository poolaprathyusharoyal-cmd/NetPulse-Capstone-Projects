import type { Alert, Analytics, Device, DeviceCreate, Summary } from '../types/analytics'

const BASE_URL = 'http://127.0.0.1:8000'

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${BASE_URL}${path}`, options)
  if (!response.ok) {
    const body = await response.json().catch(() => ({ detail: 'Request failed' }))
    throw new Error(typeof body.detail === 'string' ? body.detail : 'Request failed')
  }
  return response.json()
}

export const api = {
  getDevices: (search = '', status = '', deviceType = '') => {
    const params = new URLSearchParams()
    if (search) params.set('search', search)
    if (status) params.set('status', status)
    if (deviceType) params.set('device_type', deviceType)
    const query = params.toString()
    return request<Device[]>(`/devices${query ? `?${query}` : ''}`)
  },
  getSummary: () => request<Summary>('/devices/summary'),
  createDevice: (device: DeviceCreate) => request<Device>('/devices', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(device),
  }),
  getAlerts: () => request<Alert[]>('/alerts'),
  getAnalytics: () => request<Analytics>('/analytics/devices'),
}
