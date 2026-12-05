import type { Analytics } from '../types/analytics'

export default function AlertAnalytics({ analytics }: { analytics: Analytics }) {
  return <>
    <section className="panel">
      <div className="alert-metrics"><article><span>Total alerts</span><strong>{analytics.total_alerts}</strong></article><article><span>Repeated-alert devices</span><strong>{analytics.repeated_alert_devices.length}</strong></article></div>
      <h2>Repeated-alert devices</h2>
      {analytics.repeated_alert_devices.length ? <div className="table-wrap"><table><thead><tr><th>Device name</th><th>Device ID</th><th>Alert count</th><th>Latest alert</th></tr></thead><tbody>{analytics.repeated_alert_devices.map((item) => <tr key={item.device_id}><td>{item.device_name}</td><td>{item.device_id}</td><td>{item.alert_count}</td><td>{item.latest_alert ? new Date(item.latest_alert).toLocaleString() : 'None'}</td></tr>)}</tbody></table></div> : <p className="empty">No repeated-alert devices.</p>}
    </section>
    <section className="panel"><h2>Latest alerts</h2>
      {analytics.latest_alerts.length ? <div className="alerts-grid">{analytics.latest_alerts.map((alert) => <article className="alert-card" key={alert.alert_id}><div className="alert-heading"><strong>{alert.device_name}</strong><span className={`severity ${alert.severity}`}>{alert.severity}</span></div><p>{alert.message}</p><time>{new Date(alert.created_at).toLocaleString()}</time></article>)}</div> : <p className="empty">No alert records.</p>}
    </section>
  </>
}
