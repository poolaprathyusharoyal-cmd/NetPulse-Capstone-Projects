export default function SearchFilters({ search, status, deviceType, setSearch, setStatus, setDeviceType, clear }: {
  search: string; status: string; deviceType: string;
  setSearch: (value: string) => void; setStatus: (value: string) => void; setDeviceType: (value: string) => void; clear: () => void
}) {
  return <div className="filters">
    <input aria-label="Search" placeholder="Search name or IP" value={search} onChange={(e) => setSearch(e.target.value)} />
    <select aria-label="Status filter" value={status} onChange={(e) => setStatus(e.target.value)}><option value="">All statuses</option><option value="online">Online</option><option value="offline">Offline</option></select>
    <select aria-label="Type filter" value={deviceType} onChange={(e) => setDeviceType(e.target.value)}><option value="">All types</option><option>Router</option><option>Switch</option><option>Server</option></select>
    <button type="button" className="secondary" onClick={clear}>Clear filters</button>
  </div>
}
