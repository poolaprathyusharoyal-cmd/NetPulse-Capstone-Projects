import type { Summary } from '../types/analytics'

export default function SummaryCards({ summary }: { summary: Summary }) {
  return <div className="summary-grid">
    <article><span>Total devices</span><strong>{summary.total}</strong></article>
    <article className="online"><span>Online</span><strong>{summary.online}</strong></article>
    <article className="offline"><span>Offline</span><strong>{summary.offline}</strong></article>
  </div>
}
