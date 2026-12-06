export interface Device {
  id: number
  name: string
  device_type: 'Router' | 'Switch' | 'Server'
  ip_address: string
  status: 'online' | 'offline'
}

export interface DeviceRegistration {
  name: string
  device_type: 'Router' | 'Switch' | 'Server'
  ip_address: string
  status: 'online' | 'offline'
}

export interface DeviceSummary {
  total: number
  online: number
  offline: number
}

export interface ApiError {
  status: number
  message: string
  detail?: unknown
}
