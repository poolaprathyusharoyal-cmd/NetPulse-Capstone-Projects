import type { DeviceSummary } from '../types/device'

interface Props {
  summary: DeviceSummary
}

export default function SummaryCards({ summary }: Props) {
  return (
    <section className="summary-grid" aria-label="Device summary">
      <article className="summary-card total"><span>Total Devices</span><strong>{summary.total}</strong></article>
      <article className="summary-card online"><span>Online Devices</span><strong>{summary.online}</strong></article>
      <article className="summary-card offline"><span>Offline Devices</span><strong>{summary.offline}</strong></article>
    </section>
  )
}
