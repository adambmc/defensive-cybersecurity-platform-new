import axios from 'axios';

// Create axios instance with base configuration
export const apiClient = axios.create({
  baseURL: '/api', // This will proxy to backend through Next.js
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging
apiClient.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error('API Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => {
    console.log(`API Response: ${response.status} ${response.config.url}`);
    return response;
  },
  (error) => {
    console.error('API Response Error:', error);
    
    if (error.response) {
      // Server responded with error status
      const message = error.response.data?.detail || error.response.data?.message || 'Server error';
      throw new Error(`${error.response.status}: ${message}`);
    } else if (error.request) {
      // Request made but no response received
      throw new Error('Network error: Unable to connect to server');
    } else {
      // Something else happened
      throw new Error(error.message || 'Unknown error occurred');
    }
  }
);

// API methods
export const api = {
  // System status
  getSystemStatus: () => apiClient.get('/status'),
  getDashboardSummary: () => apiClient.get('/dashboard/summary'),

  // Alerts
  getAlerts: (params?: { limit?: number; severity?: string; status?: string }) => 
    apiClient.get('/alerts', { params }),
  getAlert: (id: string) => apiClient.get(`/alerts/${id}`),
  updateAlertStatus: (id: string, status: string, notes?: string) => 
    apiClient.patch(`/alerts/${id}`, { status, notes }),
  getAlertStatistics: () => apiClient.get('/alerts/statistics'),

  // Network
  getNetworkStatus: () => apiClient.get('/network/status'),
  getNetworkDevices: () => apiClient.get('/network/devices'),
  triggerNetworkScan: () => apiClient.post('/network/scan'),

  // Security events
  getSecurityEvents: (params?: { limit?: number; event_type?: string }) => 
    apiClient.get('/security/events', { params }),

  // Threat intelligence
  getThreatIndicators: () => apiClient.get('/threats/indicators'),
};

export default api;