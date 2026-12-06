import { useEffect, useState } from 'react'
import DeviceTable from './components/DeviceTable'
import SummaryCards from './components/SummaryCards'
import { fetchDevices, type Device } from './services/deviceApi'

export default function App() {
  const [devices, setDevices] = useState<Device[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let active = true

    fetchDevices()
      .then((records) => {
        if (active) setDevices(records)
      })
      .catch((reason: unknown) => {
        if (active) {
          setError(reason instanceof Error ? reason.message : 'Unable to load devices')
        }
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [])

  const online = devices.filter((device) => device.status.toLowerCase() === 'online').length
  const offline = devices.filter((device) => device.status.toLowerCase() === 'offline').length

  return (
    <main className="dashboard-shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">Network Operations</p>
          <h1>NetPulse — Network Device Dashboard</h1>
        </div>
        <div className="live-indicator" aria-label="Dashboard data source">
          <span aria-hidden="true" /> API connected
        </div>
      </header>

      <SummaryCards total={devices.length} online={online} offline={offline} />

      <section className="inventory-panel" aria-labelledby="inventory-heading">
        <div className="panel-heading">
          <div>
            <p className="section-kicker">Infrastructure</p>
            <h2 id="inventory-heading">Device inventory</h2>
          </div>
          <span className="device-count">{devices.length} devices</span>
        </div>

        {loading && <p className="loading-state" role="status">Loading devices...</p>}
        {!loading && error && <p className="error-state" role="alert">{error}</p>}
        {!loading && !error && <DeviceTable devices={devices} />}
      </section>
    </main>
  )
}
