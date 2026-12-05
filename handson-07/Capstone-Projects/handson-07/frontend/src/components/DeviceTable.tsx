import type { Device } from '../types/analytics'

export default function DeviceTable({ devices }: { devices: Device[] }) {
  if (!devices.length) return <p className="empty">No devices match the current filters.</p>
  return <div className="table-wrap"><table><thead><tr><th>Name</th><th>Type</th><th>IP address</th><th>Status</th></tr></thead><tbody>
    {devices.map((device) => <tr key={device.id}><td>{device.name}</td><td>{device.device_type}</td><td>{device.ip_address}</td><td><span className={`status ${device.status}`}>{device.status}</span></td></tr>)}
  </tbody></table></div>
}
