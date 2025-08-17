#!/usr/bin/env python3
"""
Tests for Alert Manager Service
"""

import pytest
import asyncio
from datetime import datetime
from services.alert_manager import AlertManager

class TestAlertManager:
    """Test cases for Alert Manager functionality"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.alert_manager = AlertManager()
    
    @pytest.mark.asyncio
    async def test_create_alert(self):
        """Test creating a new alert"""
        alert_data = {
            "type": "TEST_ALERT",
            "message": "Test alert message",
            "severity": "HIGH",
            "metadata": {"source_ip": "192.168.1.100"}
        }
        
        alert = await self.alert_manager.create_alert(alert_data)
        
        assert alert is not None
        assert alert["type"] == "TEST_ALERT"
        assert alert["severity"] == "HIGH"
        assert alert["status"] == "OPEN"
        assert "id" in alert
        assert "timestamp" in alert
    
    @pytest.mark.asyncio
    async def test_get_alerts(self):
        """Test retrieving alerts"""
        # Create test alerts
        await self.alert_manager.create_alert({
            "type": "HIGH_ALERT",
            "message": "High severity alert",
            "severity": "HIGH"
        })
        
        await self.alert_manager.create_alert({
            "type": "LOW_ALERT",
            "message": "Low severity alert",
            "severity": "LOW"
        })
        
        # Get all alerts
        all_alerts = await self.alert_manager.get_alerts()
        assert len(all_alerts) >= 2
        
        # Get filtered alerts
        high_alerts = await self.alert_manager.get_alerts(severity="HIGH")
        assert len(high_alerts) >= 1
        assert all(alert["severity"] == "HIGH" for alert in high_alerts)
    
    @pytest.mark.asyncio
    async def test_update_alert_status(self):
        """Test updating alert status"""
        # Create test alert
        alert_data = {
            "type": "TEST_UPDATE",
            "message": "Test status update",
            "severity": "MEDIUM"
        }
        
        alert = await self.alert_manager.create_alert(alert_data)
        alert_id = alert["id"]
        
        # Update status
        success = await self.alert_manager.update_alert_status(
            alert_id, "ACKNOWLEDGED", "Test note"
        )
        
        assert success is True
        
        # Verify update
        updated_alert = await self.alert_manager.get_alert_by_id(alert_id)
        assert updated_alert["status"] == "ACKNOWLEDGED"
        assert "notes" in updated_alert
    
    @pytest.mark.asyncio
    async def test_alert_statistics(self):
        """Test alert statistics generation"""
        # Create test alerts
        await self.alert_manager.create_alert({
            "type": "STAT_TEST_1",
            "message": "Statistics test 1",
            "severity": "HIGH"
        })
        
        await self.alert_manager.create_alert({
            "type": "STAT_TEST_2",
            "message": "Statistics test 2",
            "severity": "LOW"
        })
        
        stats = await self.alert_manager.get_alert_statistics()
        
        assert stats is not None
        assert "total_alerts" in stats
        assert "severity_distribution" in stats
        assert "type_distribution" in stats
        assert stats["total_alerts"] >= 2
    
    @pytest.mark.asyncio
    async def test_alert_not_found(self):
        """Test handling non-existent alert"""
        result = await self.alert_manager.get_alert_by_id("nonexistent_id")
        assert result is None
        
        success = await self.alert_manager.update_alert_status(
            "nonexistent_id", "CLOSED"
        )
        assert success is False

if __name__ == "__main__":
    pytest.main([__file__])