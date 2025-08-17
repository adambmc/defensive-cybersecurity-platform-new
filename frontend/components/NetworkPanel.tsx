import { useState, useEffect } from 'react';
import { Network, Wifi, WifiOff, Search, RefreshCw } from 'lucide-react';
import { NetworkDevice, SystemStatus } from '../utils/types';
import { api } from '../utils/api';

export default function NetworkPanel() {
  const [devices, setDevices] = useState<NetworkDevice[]>([]);
  const [networkStatus, setNetworkStatus] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [scanning, setScanning] = useState(false);

  useEffect(() => {
    fetchNetworkData();
  }, []);

  const fetchNetworkData = async () => {
    try {
      setLoading(true);
      
      // Fetch network devices
      const devicesResponse = await api.getNetworkDevices();
      setDevices(devicesResponse.data.devices || []);
      
      // Fetch network status
      const statusResponse = await api.getNetworkStatus();
      setNetworkStatus(statusResponse.data);
      
    } catch (error) {
      console.error('Failed to fetch network data:', error);
    } finally {
      setLoading(false);
    }
  };

  const triggerNetworkScan = async () => {
    try {
      setScanning(true);
      await api.triggerNetworkScan();
      
      // Wait a moment then refresh data
      setTimeout(() => {
        fetchNetworkData();
        setScanning(false);
      }, 3000);
      
    } catch (error) {
      console.error('Failed to trigger network scan:', error);
      setScanning(false);
    }
  };

  const getDeviceIcon = (status: string) => {
    return status === 'ACTIVE' 
      ? <Wifi className="h-4 w-4 text-green-500" />
      : <WifiOff className="h-4 w-4 text-gray-400" />;
  };

  const getDeviceTypeColor = (deviceType?: string) => {
    switch (deviceType?.toLowerCase()) {
      case 'router': return 'bg-blue-100 text-blue-800';
      case 'server': return 'bg-purple-100 text-purple-800';
      case 'workstation': return 'bg-green-100 text-green-800';
      case 'mobile': return 'bg-orange-100 text-orange-800';
      default: return 'bg-gray-100 text-gray-800';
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
      {/* Network Status */}
      {networkStatus && (
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Network Monitoring Status</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="text-center">
              <div className="text-2xl font-bold text-gray-900">
                {networkStatus.is_running ? '🟢' : '🔴'}
              </div>
              <div className="text-sm text-gray-500">Monitor Status</div>
              <div className="text-xs text-gray-400">
                {networkStatus.is_running ? 'Active' : 'Inactive'}
              </div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-gray-900">
                {networkStatus.arp_entries || 0}
              </div>
              <div className="text-sm text-gray-500">ARP Entries</div>
              <div className="text-xs text-gray-400">Cached devices</div>
            </div>
            <div className="text-center">
              <div className="text-lg font-bold text-gray-900">
                {networkStatus.monitoring_network || 'N/A'}
              </div>
              <div className="text-sm text-gray-500">Network Range</div>
              <div className="text-xs text-gray-400">Monitored subnet</div>
            </div>
          </div>
        </div>
      )}

      {/* Network Controls */}
      <div className="bg-white p-6 rounded-lg shadow">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-medium text-gray-900">Network Discovery</h3>
          <div className="flex space-x-2">
            <button
              onClick={fetchNetworkData}
              disabled={scanning}
              className="flex items-center bg-gray-600 hover:bg-gray-700 disabled:bg-gray-400 text-white px-4 py-2 rounded-md text-sm"
            >
              <RefreshCw className={`h-4 w-4 mr-2 ${scanning ? 'animate-spin' : ''}`} />
              Refresh
            </button>
            <button
              onClick={triggerNetworkScan}
              disabled={scanning}
              className="flex items-center bg-primary-600 hover:bg-primary-700 disabled:bg-primary-400 text-white px-4 py-2 rounded-md text-sm"
            >
              <Search className={`h-4 w-4 mr-2 ${scanning ? 'animate-spin' : ''}`} />
              {scanning ? 'Scanning...' : 'Scan Network'}
            </button>
          </div>
        </div>
        <div className="text-sm text-gray-600">
          <p>🛡️ <strong>Defensive Scanning:</strong> This feature performs authorized network discovery 
          on your own network for security assessment purposes only.</p>
        </div>
      </div>

      {/* Devices List */}
      <div className="bg-white rounded-lg shadow">
        <div className="px-6 py-4 border-b border-gray-200">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-medium text-gray-900">
              Discovered Network Devices
            </h3>
            <span className="text-sm text-gray-500">
              {devices.length} device{devices.length !== 1 ? 's' : ''} found
            </span>
          </div>
        </div>

        {devices.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Device
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    IP Address
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    MAC Address
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Type
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Last Seen
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Status
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {devices.map((device, index) => (
                  <tr key={device.id || index} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center">
                        {getDeviceIcon(device.status)}
                        <div className="ml-3">
                          <div className="text-sm font-medium text-gray-900">
                            {device.hostname || 'Unknown Device'}
                          </div>
                        </div>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {device.ip}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500 font-mono">
                      {device.mac || 'N/A'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`inline-flex px-2 py-1 text-xs font-medium rounded-full ${getDeviceTypeColor(device.device_type)}`}>
                        {device.device_type || 'Unknown'}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {new Date(device.last_seen).toLocaleString()}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`inline-flex px-2 py-1 text-xs font-medium rounded-full ${
                        device.status === 'ACTIVE' 
                          ? 'bg-green-100 text-green-800' 
                          : 'bg-gray-100 text-gray-800'
                      }`}>
                        {device.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="text-center py-12">
            <Network className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-500 mb-2">No network devices discovered</p>
            <p className="text-sm text-gray-400">
              Try running a network scan to discover devices on your network
            </p>
          </div>
        )}
      </div>
    </div>
  );
}