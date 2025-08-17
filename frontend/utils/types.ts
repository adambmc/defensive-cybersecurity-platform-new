// Type definitions for the cybersecurity platform

export interface Alert {
  id: string;
  type: string;
  message: string;
  severity: 'LOW' | 'MEDIUM' | 'HIGH';
  status: 'OPEN' | 'ACKNOWLEDGED' | 'CLOSED';
  timestamp: string;
  created_at: string;
  updated_at: string;
  metadata?: {
    source_ip?: string;
    old_mac?: string;
    new_mac?: string;
    connection_count?: number;
    [key: string]: any;
  };
  notes?: Array<{
    timestamp: string;
    note: string;
  }>;
}

export interface SystemStatus {
  system: string;
  services: {
    network_monitor: boolean;
    alert_manager: boolean;
  };
  network?: {
    is_running: boolean;
    monitoring_network: string | null;
    interfaces: string[];
    arp_entries: number;
    monitored_ips: string[];
  };
  timestamp: string;
}

export interface NetworkDevice {
  id?: number;
  ip: string;
  mac: string;
  hostname?: string;
  device_type?: string;
  last_seen: string;
  status: 'ACTIVE' | 'INACTIVE';
}

export interface SecurityEvent {
  id: number;
  event_type: string;
  source_ip?: string;
  destination_ip?: string;
  source_port?: number;
  destination_port?: number;
  protocol?: string;
  description: string;
  severity: 'LOW' | 'MEDIUM' | 'HIGH';
  timestamp: string;
  raw_data?: any;
}

export interface DashboardSummary {
  system_status: string;
  active_alerts: number;
  network_devices: number;
  recent_threats: number;
  monitoring_status: string;
}

export interface AlertStatistics {
  total_alerts: number;
  alerts_last_24h: number;
  alerts_last_hour: number;
  severity_distribution: {
    [key: string]: number;
  };
  type_distribution: {
    [key: string]: number;
  };
  status_distribution: {
    [key: string]: number;
  };
  last_updated: string;
}

export interface ThreatIndicator {
  type: 'ip' | 'domain' | 'hash' | 'url';
  value: string;
  description: string;
  severity: 'LOW' | 'MEDIUM' | 'HIGH';
  last_seen: string;
}