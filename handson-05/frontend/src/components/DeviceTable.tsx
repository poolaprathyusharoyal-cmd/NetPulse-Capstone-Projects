import type { Device } from '../services/deviceApi'

type Props = {
  devices: Device[]
}

export default function DeviceTable({ devices }: Props) {
  if (devices.length === 0) {
    return <p className="empty-state">No devices have been registered.</p>
  }

  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Device ID</th>
            <th>Device Name</th>
            <th>Type</th>
            <th>IP Address</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {devices.map((device) => (
            <tr key={String(device.id)}>
              <td data-label="Device ID"><span className="device-id">{device.id}</span></td>
              <td data-label="Device Name"><strong>{device.name}</strong></td>
              <td data-label="Type"><span className="type-label">{device.device_type}</span></td>
              <td data-label="IP Address" className="mono">{device.ip_address}</td>
              <td data-label="Status">
                <span className={`status-badge ${device.status.toLowerCase()}`}>
                  <span className="status-dot" aria-hidden="true" />
                  {device.status}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
