import { useState, useEffect } from 'react';
import { Shield, AlertTriangle, Activity, Network, Eye, BarChart3 } from 'lucide-react';
import { Alert, SystemStatus, DashboardSummary } from '../utils/types';
import AlertsPanel from './AlertsPanel';
import NetworkPanel from './NetworkPanel';
import StatisticsPanel from './StatisticsPanel';
import StatusCard from './StatusCard';
import { api } from '../utils/api';

interface DashboardProps {
  systemStatus: SystemStatus | null;
  alerts: Alert[];
  onRefresh: () => void;
}

export default function Dashboard({ systemStatus, alerts, onRefresh }: DashboardProps) {
  const [activeTab, setActiveTab] = useState<'overview' | 'alerts' | 'network' | 'events'>('overview');
  const [dashboardSummary, setDashboardSummary] = useState<DashboardSummary | null>(null);
  const [lastUpdated, setLastUpdated] = useState<Date>(new Date());

  // Fetch dashboard summary
  useEffect(() => {
    const fetchSummary = async () => {
      try {
        const response = await api.getDashboardSummary();
        setDashboardSummary(response.data);
        setLastUpdated(new Date());
      } catch (error) {
        console.error('Failed to fetch dashboard summary:', error);
      }
    };

    fetchSummary();
    const interval = setInterval(fetchSummary, 30000); // Update every 30 seconds

    return () => clearInterval(interval);
  }, []);

  const getSystemStatusColor = () => {
    if (!systemStatus) return 'gray';
    if (systemStatus.system === 'active' && systemStatus.services.network_monitor) {
      return 'green';
    }
    return 'red';
  };

  const getAlertSeverityColor = (severity: string) => {
    switch (severity) {
      case 'HIGH': return 'red';
      case 'MEDIUM': return 'yellow';
      case 'LOW': return 'blue';
      default: return 'gray';
    }
  };

  const tabs = [
    { id: 'overview', label: 'Overview', icon: BarChart3 },
    { id: 'alerts', label: 'Alerts', icon: AlertTriangle },
    { id: 'network', label: 'Network', icon: Network },
    { id: 'events', label: 'Events', icon: Eye },
  ];

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center">
              <Shield className="h-8 w-8 text-primary-600 mr-3" />
              <div>
                <h1 className="text-2xl font-bold text-gray-900">
                  Defensive Cybersecurity Platform
                </h1>
                <p className="text-sm text-gray-500">
                  Network Security Monitoring & Threat Detection
                </p>
              </div>
            </div>
            <div className="flex items-center space-x-4">
              <div className="text-right">
                <div className="text-sm text-gray-500">Last Updated</div>
                <div className="text-sm font-medium text-gray-900">
                  {lastUpdated.toLocaleTimeString()}
                </div>
              </div>
              <button
                onClick={onRefresh}
                className="bg-primary-600 hover:bg-primary-700 text-white px-4 py-2 rounded-md text-sm font-medium transition-colors"
              >
                Refresh
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Navigation Tabs */}
      <nav className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex space-x-8">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id as any)}
                  className={`flex items-center px-3 py-4 text-sm font-medium border-b-2 transition-colors ${
                    activeTab === tab.id
                      ? 'border-primary-500 text-primary-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  <Icon className="h-4 w-4 mr-2" />
                  {tab.label}
                </button>
              );
            })}
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* System Status Banner */}
        <div className="mb-8">
          <StatusCard
            title="System Status"
            status={systemStatus?.system || 'unknown'}
            color={getSystemStatusColor()}
            details={[
              { label: 'Network Monitor', value: systemStatus?.services.network_monitor ? 'Active' : 'Inactive' },
              { label: 'Alert Manager', value: systemStatus?.services.alert_manager ? 'Active' : 'Inactive' },
              { label: 'Monitoring Network', value: systemStatus?.network?.monitoring_network || 'N/A' },
            ]}
          />
        </div>

        {/* Tab Content */}
        {activeTab === 'overview' && (
          <div className="space-y-8">
            {/* Summary Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <div className="bg-white overflow-hidden shadow rounded-lg">
                <div className="p-5">
                  <div className="flex items-center">
                    <div className="flex-shrink-0">
                      <Activity className="h-6 w-6 text-gray-400" />
                    </div>
                    <div className="ml-5 w-0 flex-1">
                      <dl>
                        <dt className="text-sm font-medium text-gray-500 truncate">
                          Active Alerts
                        </dt>
                        <dd className="text-lg font-medium text-gray-900">
                          {dashboardSummary?.active_alerts || 0}
                        </dd>
                      </dl>
                    </div>
                  </div>
                </div>
              </div>

              <div className="bg-white overflow-hidden shadow rounded-lg">
                <div className="p-5">
                  <div className="flex items-center">
                    <div className="flex-shrink-0">
                      <Network className="h-6 w-6 text-gray-400" />
                    </div>
                    <div className="ml-5 w-0 flex-1">
                      <dl>
                        <dt className="text-sm font-medium text-gray-500 truncate">
                          Network Devices
                        </dt>
                        <dd className="text-lg font-medium text-gray-900">
                          {dashboardSummary?.network_devices || 0}
                        </dd>
                      </dl>
                    </div>
                  </div>
                </div>
              </div>

              <div className="bg-white overflow-hidden shadow rounded-lg">
                <div className="p-5">
                  <div className="flex items-center">
                    <div className="flex-shrink-0">
                      <AlertTriangle className="h-6 w-6 text-gray-400" />
                    </div>
                    <div className="ml-5 w-0 flex-1">
                      <dl>
                        <dt className="text-sm font-medium text-gray-500 truncate">
                          Recent Threats
                        </dt>
                        <dd className="text-lg font-medium text-gray-900">
                          {dashboardSummary?.recent_threats || 0}
                        </dd>
                      </dl>
                    </div>
                  </div>
                </div>
              </div>

              <div className="bg-white overflow-hidden shadow rounded-lg">
                <div className="p-5">
                  <div className="flex items-center">
                    <div className="flex-shrink-0">
                      <Shield className="h-6 w-6 text-gray-400" />
                    </div>
                    <div className="ml-5 w-0 flex-1">
                      <dl>
                        <dt className="text-sm font-medium text-gray-500 truncate">
                          Protection Status
                        </dt>
                        <dd className="text-lg font-medium text-gray-900">
                          {dashboardSummary?.monitoring_status || 'Unknown'}
                        </dd>
                      </dl>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Recent Alerts */}
            <div className="bg-white shadow rounded-lg">
              <div className="px-4 py-5 sm:p-6">
                <h3 className="text-lg leading-6 font-medium text-gray-900 mb-4">
                  Recent Security Alerts
                </h3>
                {alerts.length > 0 ? (
                  <div className="space-y-3">
                    {alerts.slice(0, 5).map((alert) => (
                      <div
                        key={alert.id}
                        className="flex items-start space-x-3 p-3 rounded-md bg-gray-50"
                      >
                        <div className={`flex-shrink-0 w-2 h-2 mt-2 rounded-full bg-${getAlertSeverityColor(alert.severity)}-500`} />
                        <div className="flex-1 min-w-0">
                          <p className="text-sm font-medium text-gray-900">{alert.message}</p>
                          <p className="text-sm text-gray-500">
                            {alert.type} • {new Date(alert.timestamp).toLocaleString()}
                          </p>
                        </div>
                        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-${getAlertSeverityColor(alert.severity)}-100 text-${getAlertSeverityColor(alert.severity)}-800`}>
                          {alert.severity}
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-gray-500 text-center py-4">No recent alerts</p>
                )}
              </div>
            </div>
          </div>
        )}

        {activeTab === 'alerts' && <AlertsPanel />}
        {activeTab === 'network' && <NetworkPanel />}
        {activeTab === 'events' && <StatisticsPanel />}
      </main>
    </div>
  );
}