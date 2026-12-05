export interface Summary { total: number; online: number; offline: number }
export interface Device { id: number; name: string; device_type: string; ip_address: string; status: string; created_at: string }
export interface DeviceCreate { name: string; device_type: 'Router' | 'Switch' | 'Server'; ip_address: string; status: 'online' | 'offline' }
export interface Alert { id: number; device_id: number; device_name: string; message: string; severity: string; created_at: string; is_demo: boolean }
export interface DeviceDistribution { device_type: string; online: number; offline: number; total: number }
export interface AlertsPerDevice { device_id: number; device_name: string; device_type: string; status: string; alert_count: number }
export interface RepeatedAlertDevice { device_id: number; device_name: string; alert_count: number; latest_alert: string | null }
export interface LatestAlert { alert_id: number; device_id: number; device_name: string; message: string; severity: string; created_at: string; is_demo: boolean }
export interface Analytics {
  device_totals: Summary
  device_distribution: DeviceDistribution[]
  total_alerts: number
  alerts_per_device: AlertsPerDevice[]
  repeated_alert_devices: RepeatedAlertDevice[]
  latest_alerts: LatestAlert[]
  offline_devices_with_critical_alerts: Array<{ device_id: number; device_name: string; alert_id: number; message: string; created_at: string }>
  high_or_critical_alert_count: number
}
