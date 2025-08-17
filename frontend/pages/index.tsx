import { useEffect, useState } from 'react';
import Head from 'next/head';
import Dashboard from '../components/Dashboard';
import { Alert, SystemStatus } from '../utils/types';
import { apiClient } from '../utils/api';

export default function Home() {
  const [systemStatus, setSystemStatus] = useState<SystemStatus | null>(null);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Fetch initial data
  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        
        // Fetch system status
        const statusResponse = await apiClient.get('/status');
        setSystemStatus(statusResponse.data);
        
        // Fetch recent alerts
        const alertsResponse = await apiClient.get('/alerts?limit=10');
        setAlerts(alertsResponse.data.alerts || []);
        
        setError(null);
      } catch (err: any) {
        console.error('Failed to fetch data:', err);
        setError(err.message || 'Failed to load dashboard data');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
    
    // Set up polling for real-time updates
    const interval = setInterval(fetchData, 10000); // Poll every 10 seconds
    
    return () => clearInterval(interval);
  }, []);

  if (loading) {
    return (
      <>
        <Head>
          <title>Cybersecurity Dashboard - Loading...</title>
        </Head>
        <div className="min-h-screen bg-gray-100 flex items-center justify-center">
          <div className="text-center">
            <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-primary-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading security dashboard...</p>
          </div>
        </div>
      </>
    );
  }

  if (error) {
    return (
      <>
        <Head>
          <title>Cybersecurity Dashboard - Error</title>
        </Head>
        <div className="min-h-screen bg-gray-100 flex items-center justify-center">
          <div className="text-center">
            <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded max-w-md">
              <strong className="font-bold">Error: </strong>
              <span className="block sm:inline">{error}</span>
            </div>
            <button 
              onClick={() => window.location.reload()} 
              className="mt-4 bg-primary-600 hover:bg-primary-700 text-white font-bold py-2 px-4 rounded"
            >
              Retry
            </button>
          </div>
        </div>
      </>
    );
  }

  return (
    <>
      <Head>
        <title>Defensive Cybersecurity Platform</title>
        <meta name="description" content="Network security monitoring and threat detection dashboard" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="icon" href="/favicon.ico" />
      </Head>
      <main className="min-h-screen bg-gray-100">
        <Dashboard 
          systemStatus={systemStatus}
          alerts={alerts}
          onRefresh={() => window.location.reload()}
        />
      </main>
    </>
  );
}