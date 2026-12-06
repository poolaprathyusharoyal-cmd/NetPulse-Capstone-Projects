import { useEffect, useState } from 'react'
import { fetchDevices, fetchSummary } from '../services/deviceApi'
import type { Device, DeviceSummary } from '../types/device'
import AddDeviceForm from './AddDeviceForm'
import DeviceTable from './DeviceTable'
import SearchFilters from './SearchFilters'
import SummaryCards from './SummaryCards'

export default function Dashboard() {
  const [devices, setDevices] = useState<Device[]>([])
  const [summary, setSummary] = useState<DeviceSummary>({ total: 0, online: 0, offline: 0 })
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState<'' | 'online' | 'offline'>('')
  const [deviceType, setDeviceType] = useState<'' | 'router' | 'switch' | 'server'>('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [formOpen, setFormOpen] = useState(false)

  async function loadSummary() {
    try {
      setSummary(await fetchSummary())
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Unable to load summary.')
    }
  }

  useEffect(() => { void loadSummary() }, [])

  useEffect(() => {
    const timeout = window.setTimeout(async () => {
      setLoading(true)
      setError('')
      try {
        setDevices(await fetchDevices({
          search,
          status: status || undefined,
          device_type: deviceType || undefined,
        }))
      } catch (caught) {
        setError(caught instanceof Error ? caught.message : 'Unable to load devices.')
      } finally {
        setLoading(false)
      }
    }, 250)
    return () => window.clearTimeout(timeout)
  }, [search, status, deviceType])

  function clearFilters() {
    setSearch('')
    setStatus('')
    setDeviceType('')
  }

  async function refreshAfterRegistration() {
    await loadSummary()
    try {
      setDevices(await fetchDevices({
        search,
        status: status || undefined,
        device_type: deviceType || undefined,
      }))
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Unable to refresh devices.')
    }
  }

  return (
    <main>
      <header className="app-header">
        <div><p className="eyebrow">NETWORK OPERATIONS</p><h1>NetPulse</h1><p className="subtitle">Device management dashboard</p></div>
        <button className="primary-button add-button" type="button" onClick={() => setFormOpen(true)}><span>+</span> Add Device</button>
      </header>
      <div className="content">
        <SummaryCards summary={summary} />
        <SearchFilters search={search} status={status} deviceType={deviceType} onSearchChange={setSearch} onStatusChange={setStatus} onDeviceTypeChange={setDeviceType} onClear={clearFilters} />
        <section className="inventory-section">
          <div className="section-heading"><div><p>Inventory</p><h2>Registered Devices</h2></div><span>{devices.length} results</span></div>
          <DeviceTable devices={devices} loading={loading} error={error} />
        </section>
      </div>
      <AddDeviceForm open={formOpen} onClose={() => setFormOpen(false)} onRegistered={refreshAfterRegistration} />
    </main>
  )
}
