import { useEffect, useState } from 'react'
import { api } from '../services/api'
import type { Analytics, Device, Summary } from '../types/analytics'
import SummaryCards from './SummaryCards'
import AddDeviceForm from './AddDeviceForm'
import SearchFilters from './SearchFilters'
import DeviceTable from './DeviceTable'
import DeviceAnalytics from './DeviceAnalytics'
import AlertAnalytics from './AlertAnalytics'

export default function Dashboard() {
  const [summary, setSummary] = useState<Summary>({ total: 0, online: 0, offline: 0 })
  const [devices, setDevices] = useState<Device[]>([])
  const [analytics, setAnalytics] = useState<Analytics | null>(null)
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('')
  const [deviceType, setDeviceType] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  async function refreshAll() {
    setLoading(true)
    setError('')
    try {
      const [nextSummary, nextAnalytics] = await Promise.all([api.getSummary(), api.getAnalytics()])
      setSummary(nextSummary)
      setAnalytics(nextAnalytics)
    } catch (err) { setError(err instanceof Error ? err.message : 'Unable to load dashboard') }
    finally { setLoading(false) }
  }

  useEffect(() => { refreshAll() }, [])
  useEffect(() => {
    api.getDevices(search, status, deviceType).then(setDevices).catch((err) => setError(err.message))
  }, [search, status, deviceType])

  if (loading) return <main className="app-shell"><p className="loading">Loading NetPulse...</p></main>
  if (error) return <main className="app-shell"><p className="error">{error}</p><button onClick={refreshAll}>Retry</button></main>

  return <main className="app-shell">
    <header className="topbar"><div><p className="eyebrow">Network operations</p><h1>NetPulse</h1></div><button className="refresh" onClick={refreshAll}>Refresh</button></header>
    <SummaryCards summary={summary} />
    <div className="dashboard-grid"><AddDeviceForm onAdded={refreshAll} /><section className="panel inventory"><h2>Device inventory</h2><SearchFilters search={search} status={status} deviceType={deviceType} setSearch={setSearch} setStatus={setStatus} setDeviceType={setDeviceType} clear={() => { setSearch(''); setStatus(''); setDeviceType('') }} /><DeviceTable devices={devices} /></section></div>
    {analytics && <><DeviceAnalytics distribution={analytics.device_distribution} /><AlertAnalytics analytics={analytics} /></>}
  </main>
}
