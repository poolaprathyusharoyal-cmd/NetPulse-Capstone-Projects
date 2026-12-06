import type { Device } from '../types/device'

interface Props {
  devices: Device[]
  loading: boolean
  error: string
}

export default function DeviceTable({ devices, loading, error }: Props) {
  if (loading) return <div className="table-state">Loading devices...</div>
  if (error) return <div className="table-state error-state">{error}</div>

  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr><th>ID</th><th>Device Name</th><th>Device Type</th><th>IP Address</th><th>Status</th></tr>
        </thead>
        <tbody>
          {devices.length === 0 ? (
            <tr><td colSpan={5} className="empty-state">No devices match the selected filters.</td></tr>
          ) : devices.map((device) => (
            <tr key={device.id}>
              <td data-label="ID">{device.id}</td>
              <td data-label="Device Name" className="device-name">{device.name}</td>
              <td data-label="Device Type">{device.device_type}</td>
              <td data-label="IP Address">{device.ip_address}</td>
              <td data-label="Status"><span className={`status-badge ${device.status}`}><i />{device.status === 'online' ? 'Online' : 'Offline'}</span></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
