export type Device = {
  id: number | string
  name: string
  device_type: string
  ip_address: string
  status: string
}

export async function fetchDevices(): Promise<Device[]> {
  const response = await fetch('/devices')
  if (!response.ok) {
    throw new Error(`Unable to load devices (HTTP ${response.status})`)
  }
  return response.json()
}
