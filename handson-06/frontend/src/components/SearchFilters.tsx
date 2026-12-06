interface Props {
  search: string
  status: '' | 'online' | 'offline'
  deviceType: '' | 'router' | 'switch' | 'server'
  onSearchChange: (value: string) => void
  onStatusChange: (value: '' | 'online' | 'offline') => void
  onDeviceTypeChange: (value: '' | 'router' | 'switch' | 'server') => void
  onClear: () => void
}

export default function SearchFilters(props: Props) {
  return (
    <section className="filter-bar" aria-label="Search and filters">
      <div className="search-control">
        <input
          type="search"
          value={props.search}
          onChange={(event) => props.onSearchChange(event.target.value)}
          placeholder="Search by device name or IP address..."
          aria-label="Search devices"
        />
      </div>
      <select
        value={props.status}
        onChange={(event) => props.onStatusChange(event.target.value as Props['status'])}
        aria-label="Filter by status"
      >
        <option value="">All Statuses</option>
        <option value="online">Online</option>
        <option value="offline">Offline</option>
      </select>
      <select
        value={props.deviceType}
        onChange={(event) => props.onDeviceTypeChange(event.target.value as Props['deviceType'])}
        aria-label="Filter by device type"
      >
        <option value="">All Device Types</option>
        <option value="router">Router</option>
        <option value="switch">Switch</option>
        <option value="server">Server</option>
      </select>
      <button className="clear-button" type="button" onClick={props.onClear}>Clear Filters</button>
    </section>
  )
}
