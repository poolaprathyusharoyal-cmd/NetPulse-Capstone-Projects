type Props = {
  total: number
  online: number
  offline: number
}

export default function SummaryCards({ total, online, offline }: Props) {
  const cards = [
    { label: 'Total Devices', value: total, tone: 'total' },
    { label: 'Online Devices', value: online, tone: 'online' },
    { label: 'Offline Devices', value: offline, tone: 'offline' },
  ]

  return (
    <section className="summary-grid" aria-label="Device summary">
      {cards.map((card) => (
        <article className={`summary-card ${card.tone}`} key={card.label}>
          <span className="summary-label">{card.label}</span>
          <strong className="summary-value">{card.value}</strong>
        </article>
      ))}
    </section>
  )
}
