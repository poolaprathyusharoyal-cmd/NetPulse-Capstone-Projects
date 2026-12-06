import { FormEvent, useState } from 'react'
import { registerDevice } from '../services/deviceApi'
import type { ApiError, DeviceRegistration } from '../types/device'

interface Props {
  open: boolean
  onClose: () => void
  onRegistered: () => void
}

const initialForm: DeviceRegistration = {
  name: '',
  device_type: 'Router',
  ip_address: '',
  status: 'online',
}

export default function AddDeviceForm({ open, onClose, onRegistered }: Props) {
  const [form, setForm] = useState<DeviceRegistration>(initialForm)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [submitting, setSubmitting] = useState(false)

  if (!open) return null

  function validIpv4(value: string): boolean {
    const parts = value.trim().split('.')
    return parts.length === 4 && parts.every((part) => /^\d+$/.test(part) && Number(part) >= 0 && Number(part) <= 255)
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    setError('')
    setSuccess('')

    if (form.name.trim().length < 2) {
      setError('Device name must contain at least 2 characters.')
      return
    }
    if (!validIpv4(form.ip_address)) {
      setError('Enter a valid IPv4 address.')
      return
    }

    setSubmitting(true)
    try {
      await registerDevice(form)
      setSuccess('Device registered successfully.')
      setForm(initialForm)
      onRegistered()
      window.setTimeout(onClose, 700)
    } catch (caught) {
      const apiError = caught as ApiError
      if (apiError.status === 409) setError(apiError.message)
      else if (apiError.status === 422) setError(apiError.message || 'Please check the submitted fields.')
      else setError(apiError.message || 'Unable to reach the server.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="modal-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) onClose() }}>
      <section className="modal" role="dialog" aria-modal="true" aria-labelledby="add-device-title">
        <div className="modal-header">
          <div><p>Inventory</p><h2 id="add-device-title">Add Device</h2></div>
          <button type="button" className="icon-button" aria-label="Close form" onClick={onClose}>×</button>
        </div>
        <form onSubmit={handleSubmit}>
          <label>Device Name<input value={form.name} onChange={(event) => setForm({ ...form, name: event.target.value })} placeholder="e.g. Chennai-Edge-Router" required /></label>
          <div className="form-row">
            <label>Device Type<select value={form.device_type} onChange={(event) => setForm({ ...form, device_type: event.target.value as DeviceRegistration['device_type'] })}><option>Router</option><option>Switch</option><option>Server</option></select></label>
            <label>Status<select value={form.status} onChange={(event) => setForm({ ...form, status: event.target.value as DeviceRegistration['status'] })}><option value="online">Online</option><option value="offline">Offline</option></select></label>
          </div>
          <label>IP Address<input value={form.ip_address} onChange={(event) => setForm({ ...form, ip_address: event.target.value })} placeholder="192.168.80.10" required /></label>
          {error && <div className="form-message error-message">{error}</div>}
          {success && <div className="form-message success-message">{success}</div>}
          <div className="form-actions"><button type="button" className="cancel-button" onClick={onClose}>Cancel</button><button type="submit" className="primary-button" disabled={submitting}>{submitting ? 'Registering...' : 'Register Device'}</button></div>
        </form>
      </section>
    </div>
  )
}
