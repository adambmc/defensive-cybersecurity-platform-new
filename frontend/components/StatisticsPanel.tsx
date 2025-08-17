import { useState, useEffect } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { Eye, Activity, TrendingUp, Shield } from 'lucide-react';
import { SecurityEvent, AlertStatistics, ThreatIndicator } from '../utils/types';
import { api } from '../utils/api';

export default function StatisticsPanel() {
  const [securityEvents, setSecurityEvents] = useState<SecurityEvent[]>([]);
  const [alertStats, setAlertStats] = useState<AlertStatistics | null>(null);
  const [threatIndicators, setThreatIndicators] = useState<ThreatIndicator[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      
      const [eventsResponse, statsResponse, threatsResponse] = await Promise.all([
        api.getSecurityEvents({ limit: 100 }),
        api.getAlertStatistics(),
        api.getThreatIndicators(),
      ]);
      
      setSecurityEvents(eventsResponse.data.events || []);
      setAlertStats(statsResponse.data);
      setThreatIndicators(threatsResponse.data.indicators || []);
      
    } catch (error) {
      console.error('Failed to fetch statistics data:', error);
    } finally {
      setLoading(false);
    }
  };

  // Prepare chart data
  const severityChartData = alertStats ? [
    { name: 'High', value: alertStats.severity_distribution.HIGH || 0, color: '#EF4444' },
    { name: 'Medium', value: alertStats.severity_distribution.MEDIUM || 0, color: '#F59E0B' },
    { name: 'Low', value: alertStats.severity_distribution.LOW || 0, color: '#3B82F6' },
  ].filter(item => item.value > 0) : [];

  const eventTypeChartData = alertStats ? Object.entries(alertStats.type_distribution).map(([type, count]) => ({
    name: type.replace(/_/g, ' '),
    value: count,
  })) : [];

  const getEventIcon = (eventType: string) => {
    switch (eventType.toLowerCase()) {
      case 'network_scan_detected': return <Activity className="h-4 w-4 text-blue-500" />;
      case 'arp_spoofing_detected': return <Shield className="h-4 w-4 text-red-500" />;
      default: return <Eye className="h-4 w-4 text-gray-500" />;
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'HIGH': return 'text-red-600 bg-red-100';
      case 'MEDIUM': return 'text-yellow-600 bg-yellow-100';
      case 'LOW': return 'text-blue-600 bg-blue-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <Eye className="h-8 w-8 text-blue-500" />
            </div>
            <div className="ml-4">
              <div className="text-2xl font-bold text-gray-900">{securityEvents.length}</div>
              <div className="text-sm text-gray-500">Security Events</div>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <Shield className="h-8 w-8 text-green-500" />
            </div>
            <div className="ml-4">
              <div className="text-2xl font-bold text-gray-900">{threatIndicators.length}</div>
              <div className="text-sm text-gray-500">Threat Indicators</div>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <TrendingUp className="h-8 w-8 text-purple-500" />
            </div>
            <div className="ml-4">
              <div className="text-2xl font-bold text-gray-900">
                {alertStats?.alerts_last_24h || 0}
              </div>
              <div className="text-sm text-gray-500">Alerts (24h)</div>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <Activity className="h-8 w-8 text-orange-500" />
            </div>
            <div className="ml-4">
              <div className="text-2xl font-bold text-gray-900">
                {alertStats?.status_distribution.OPEN || 0}
              </div>
              <div className="text-sm text-gray-500">Open Alerts</div>
            </div>
          </div>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Alert Severity Distribution */}
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Alert Severity Distribution</h3>
          {severityChartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <PieChart>
                <Pie
                  data={severityChartData}
                  cx="50%"
                  cy="50%"
                  innerRadius={40}
                  outerRadius={80}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {severityChartData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="text-center py-8 text-gray-500">No data available</div>
          )}
        </div>

        {/* Event Types */}
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Alert Types</h3>
          {eventTypeChartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={eventTypeChartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" angle={-45} textAnchor="end" height={80} fontSize={12} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#3B82F6" />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="text-center py-8 text-gray-500">No data available</div>
          )}
        </div>
      </div>

      {/* Recent Security Events */}
      <div className="bg-white rounded-lg shadow">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Recent Security Events</h3>
        </div>
        {securityEvents.length > 0 ? (
          <div className="divide-y divide-gray-200">
            {securityEvents.slice(0, 10).map((event) => (
              <div key={event.id} className="px-6 py-4 hover:bg-gray-50">
                <div className="flex items-start space-x-3">
                  {getEventIcon(event.event_type)}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center space-x-2 mb-1">
                      <span className="text-sm font-medium text-gray-900">
                        {event.event_type.replace(/_/g, ' ')}
                      </span>
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${getSeverityColor(event.severity)}`}>
                        {event.severity}
                      </span>
                    </div>
                    <p className="text-sm text-gray-600 mb-1">{event.description}</p>
                    <div className="flex items-center space-x-4 text-xs text-gray-500">
                      <span>Source: {event.source_ip || 'N/A'}</span>
                      <span>Destination: {event.destination_ip || 'N/A'}</span>
                      <span>{new Date(event.timestamp).toLocaleString()}</span>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-12">
            <Eye className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-500">No security events recorded</p>
          </div>
        )}
      </div>

      {/* Threat Indicators */}
      <div className="bg-white rounded-lg shadow">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Threat Intelligence Indicators</h3>
        </div>
        {threatIndicators.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Type
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Value
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Description
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Severity
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Last Seen
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {threatIndicators.map((indicator, index) => (
                  <tr key={index} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                      {indicator.type.toUpperCase()}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500 font-mono">
                      {indicator.value}
                    </td>
                    <td className="px-6 py-4 text-sm text-gray-500">
                      {indicator.description}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${getSeverityColor(indicator.severity)}`}>
                        {indicator.severity}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {new Date(indicator.last_seen).toLocaleString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="text-center py-12">
            <Shield className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-500">No threat indicators available</p>
          </div>
        )}
      </div>
    </div>
  );
}