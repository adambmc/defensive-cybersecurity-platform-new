#!/usr/bin/env python3
"""
Tests for API endpoints
"""

import pytest
from fastapi.testclient import TestClient
from main import app

class TestAPI:
    """Test cases for API endpoints"""
    
    def setup_method(self):
        """Set up test client"""
        self.client = TestClient(app)
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = self.client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Defensive Cybersecurity Platform API"
        assert data["status"] == "active"
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = self.client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "api" in data
        assert data["api"] == "healthy"
    
    def test_system_status(self):
        """Test system status endpoint"""
        response = self.client.get("/api/v1/status")
        assert response.status_code == 200
        data = response.json()
        assert "system" in data
        assert "services" in data
    
    def test_alerts_endpoint(self):
        """Test alerts endpoint"""
        response = self.client.get("/api/v1/alerts")
        assert response.status_code == 200
        data = response.json()
        assert "alerts" in data
        assert "count" in data
        assert isinstance(data["alerts"], list)
    
    def test_alerts_with_filters(self):
        """Test alerts endpoint with filters"""
        response = self.client.get("/api/v1/alerts?severity=HIGH&limit=10")
        assert response.status_code == 200
        data = response.json()
        assert "filters" in data
        assert data["filters"]["severity"] == "HIGH"
        assert data["filters"]["limit"] == 10
    
    def test_network_status(self):
        """Test network status endpoint"""
        response = self.client.get("/api/v1/network/status")
        # May return 503 if network monitor not running, which is expected in tests
        assert response.status_code in [200, 503]
    
    def test_network_devices(self):
        """Test network devices endpoint"""
        response = self.client.get("/api/v1/network/devices")
        # May return 503 if network monitor not running, which is expected in tests
        assert response.status_code in [200, 503]
    
    def test_security_events(self):
        """Test security events endpoint"""
        response = self.client.get("/api/v1/security/events")
        assert response.status_code == 200
        data = response.json()
        assert "events" in data
        assert "count" in data
    
    def test_dashboard_summary(self):
        """Test dashboard summary endpoint"""
        response = self.client.get("/api/v1/dashboard/summary")
        assert response.status_code == 200
        data = response.json()
        assert "system_status" in data
        assert "monitoring_status" in data
    
    def test_invalid_alert_status_update(self):
        """Test invalid alert status update"""
        response = self.client.patch("/api/v1/alerts/invalid_id", 
                                   json={"status": "INVALID_STATUS"})
        assert response.status_code == 400
    
    def test_missing_alert_id(self):
        """Test accessing non-existent alert"""
        response = self.client.get("/api/v1/alerts/nonexistent_id")
        # May return 404 or 503 depending on service availability
        assert response.status_code in [404, 503]

if __name__ == "__main__":
    pytest.main([__file__])