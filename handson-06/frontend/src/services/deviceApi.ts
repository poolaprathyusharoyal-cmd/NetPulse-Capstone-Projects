import type { ApiError, Device, DeviceRegistration, DeviceSummary } from '../types/device'

export interface DeviceFilters {
  search?: string
  status?: 'online' | 'offline'
  device_type?: 'router' | 'switch' | 'server'
}

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let detail: unknown
    try {
      detail = await response.json()
    } catch {
      detail = undefined
    }

    let message = `Request failed with status ${response.status}`
    if (typeof detail === 'object' && detail !== null && 'detail' in detail) {
      const detailValue = (detail as { detail: unknown }).detail
      if (typeof detailValue === 'string') message = detailValue
      if (Array.isArray(detailValue)) message = 'Please check the submitted device fields.'
    }

    const error: ApiError = { status: response.status, message, detail }
    throw error
  }
  return response.json() as Promise<T>
}

export async function fetchDevices(filters: DeviceFilters = {}): Promise<Device[]> {
  const params = new URLSearchParams()
  if (filters.search?.trim()) params.set('search', filters.search.trim())
  if (filters.status) params.set('status', filters.status)
  if (filters.device_type) params.set('device_type', filters.device_type)
  const query = params.toString()
  const response = await fetch(query ? `/devices?${query}` : '/devices')
  return handleResponse<Device[]>(response)
}

export async function registerDevice(data: DeviceRegistration): Promise<Device> {
  const response = await fetch('/devices', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  })
  return handleResponse<Device>(response)
}

export async function fetchSummary(): Promise<DeviceSummary> {
  const response = await fetch('/devices/summary')
  return handleResponse<DeviceSummary>(response)
}

export async function fetchDeviceDetails(id: number): Promise<Device> {
  const response = await fetch(`/devices/${id}`)
  return handleResponse<Device>(response)
}
