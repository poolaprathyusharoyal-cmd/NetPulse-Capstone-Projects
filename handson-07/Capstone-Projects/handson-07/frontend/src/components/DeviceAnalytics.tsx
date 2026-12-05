import type { DeviceDistribution } from '../types/analytics'

export default function DeviceAnalytics({ distribution }: { distribution: DeviceDistribution[] }) {
  return <section className="panel"><h2>Device analytics</h2><div className="distribution">
    {distribution.map((item) => {
      const onlineWidth = item.total ? (item.online / item.total) * 100 : 0
      const offlineWidth = item.total ? (item.offline / item.total) * 100 : 0
      return <div className="distribution-row" key={item.device_type}>
        <div className="distribution-label"><strong>{item.device_type}</strong><span>{item.total} total</span></div>
        <div className="stacked-bar"><div className="online-bar" style={{ width: `${onlineWidth}%` }} /><div className="offline-bar" style={{ width: `${offlineWidth}%` }} /></div>
        <div className="bar-counts"><span>{item.online} online</span><span>{item.offline} offline</span></div>
      </div>
    })}
  </div></section>
}
