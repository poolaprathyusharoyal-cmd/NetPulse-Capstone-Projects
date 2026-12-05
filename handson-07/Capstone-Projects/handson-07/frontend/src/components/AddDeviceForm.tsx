import { useState } from 'react'
import { api } from '../services/api'
import type { DeviceCreate } from '../types/analytics'

export default function AddDeviceForm({ onAdded }: { onAdded: () => void }) {
  const [form, setForm] = useState<DeviceCreate>({ name: '', device_type: 'Router', ip_address: '', status: 'online' })
  const [error, setError] = useState('')

  function submitNative(event: React.FormEvent) {
    event.preventDefault()
    api.createDevice(form).then(() => { setForm({ name: '', device_type: 'Router', ip_address: '', status: 'online' }); setError(''); onAdded() }).catch((err) => setError(err.message))
  }

  return <section className="panel">
    <h2>Add device</h2>
    <form onSubmit={submitNative}>
      <input aria-label="Device name" placeholder="Device name" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
      <select aria-label="Device type" value={form.device_type} onChange={(e) => setForm({ ...form, device_type: e.target.value as DeviceCreate['device_type'] })}><option>Router</option><option>Switch</option><option>Server</option></select>
      <input aria-label="IP address" placeholder="IPv4 address" required value={form.ip_address} onChange={(e) => setForm({ ...form, ip_address: e.target.value })} />
      <select aria-label="Status" value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value as DeviceCreate['status'] })}><option>online</option><option>offline</option></select>
      <button type="submit">Add device</button>
    </form>
    {error && <p className="error">{error}</p>}
  </section>
}
