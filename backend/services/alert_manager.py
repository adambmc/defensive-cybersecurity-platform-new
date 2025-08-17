#!/usr/bin/env python3
"""
Alert Manager Service
Manages security alerts, notifications, and incident response workflows.
"""

import asyncio
import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)

class AlertManager:
    """
    Manages security alerts and provides incident response capabilities.
    """
    
    def __init__(self):
        self.alerts = []  # In-memory storage for alerts
        self.alert_handlers = {}
        self.max_alerts = 1000  # Maximum alerts to keep in memory
        
    async def create_alert(self, alert_data: Dict):
        """Create a new security alert"""
        try:
            alert = {
                "id": f"alert_{len(self.alerts) + 1}",
                "type": alert_data.get("type", "UNKNOWN"),
                "message": alert_data.get("message", ""),
                "severity": alert_data.get("severity", "LOW"),
                "timestamp": alert_data.get("timestamp", datetime.now().isoformat()),
                "status": "OPEN",
                "metadata": alert_data.get("metadata", {}),
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            
            # Add to alerts list
            self.alerts.append(alert)
            
            # Keep only recent alerts to prevent memory issues
            if len(self.alerts) > self.max_alerts:
                self.alerts = self.alerts[-self.max_alerts:]
            
            # Handle alert based on severity
            await self._handle_alert(alert)
            
            logger.info(f"Alert created: {alert['id']} - {alert['type']} - {alert['severity']}")
            
            return alert
            
        except Exception as e:
            logger.error(f"Failed to create alert: {e}")
            raise
    
    async def _handle_alert(self, alert: Dict):
        """Handle alert based on type and severity"""
        try:
            alert_type = alert["type"]
            severity = alert["severity"]
            
            # Automatic response for high-severity alerts
            if severity == "HIGH":
                await self._handle_high_severity_alert(alert)
            elif severity == "MEDIUM":
                await self._handle_medium_severity_alert(alert)
            
            # Execute custom handlers if registered
            if alert_type in self.alert_handlers:
                await self.alert_handlers[alert_type](alert)
                
        except Exception as e:
            logger.error(f"Failed to handle alert {alert.get('id', 'unknown')}: {e}")
    
    async def _handle_high_severity_alert(self, alert: Dict):
        """Handle high-severity alerts with immediate response"""
        logger.critical(f"HIGH SEVERITY ALERT: {alert['message']}")
        
        # Add automatic response actions here
        if alert["type"] == "ARP_SPOOFING_DETECTED":
            # Log detailed information for investigation
            logger.critical(f"ARP Spoofing Details: {alert['metadata']}")
            
            # Could add automatic network isolation here in production
            await self._add_to_investigation_queue(alert)
    
    async def _handle_medium_severity_alert(self, alert: Dict):
        """Handle medium-severity alerts"""
        logger.warning(f"MEDIUM SEVERITY ALERT: {alert['message']}")
        
        # Add to monitoring queue for further analysis
        await self._add_to_monitoring_queue(alert)
    
    async def _add_to_investigation_queue(self, alert: Dict):
        """Add alert to investigation queue for detailed analysis"""
        alert["investigation_status"] = "QUEUED"
        alert["investigation_priority"] = "HIGH"
        logger.info(f"Alert {alert['id']} added to investigation queue")
    
    async def _add_to_monitoring_queue(self, alert: Dict):
        """Add alert to monitoring queue for continued observation"""
        alert["monitoring_status"] = "ACTIVE"
        logger.info(f"Alert {alert['id']} added to monitoring queue")
    
    async def get_alerts(self, limit: int = 50, severity: Optional[str] = None, 
                        status: Optional[str] = None) -> List[Dict]:
        """Get alerts with optional filtering"""
        try:
            filtered_alerts = self.alerts.copy()
            
            # Filter by severity if specified
            if severity:
                filtered_alerts = [a for a in filtered_alerts if a["severity"] == severity]
            
            # Filter by status if specified
            if status:
                filtered_alerts = [a for a in filtered_alerts if a["status"] == status]
            
            # Sort by timestamp (newest first)
            filtered_alerts.sort(key=lambda x: x["timestamp"], reverse=True)
            
            # Apply limit
            return filtered_alerts[:limit]
            
        except Exception as e:
            logger.error(f"Failed to get alerts: {e}")
            return []
    
    async def get_alert_by_id(self, alert_id: str) -> Optional[Dict]:
        """Get specific alert by ID"""
        try:
            for alert in self.alerts:
                if alert["id"] == alert_id:
                    return alert
            return None
            
        except Exception as e:
            logger.error(f"Failed to get alert {alert_id}: {e}")
            return None
    
    async def update_alert_status(self, alert_id: str, status: str, notes: Optional[str] = None) -> bool:
        """Update alert status and add notes"""
        try:
            for alert in self.alerts:
                if alert["id"] == alert_id:
                    alert["status"] = status
                    alert["updated_at"] = datetime.now().isoformat()
                    
                    if notes:
                        if "notes" not in alert:
                            alert["notes"] = []
                        alert["notes"].append({
                            "timestamp": datetime.now().isoformat(),
                            "note": notes
                        })
                    
                    logger.info(f"Alert {alert_id} status updated to {status}")
                    return True
            
            logger.warning(f"Alert {alert_id} not found")
            return False
            
        except Exception as e:
            logger.error(f"Failed to update alert {alert_id}: {e}")
            return False
    
    async def get_alert_statistics(self) -> Dict:
        """Get alert statistics and metrics"""
        try:
            now = datetime.now()
            last_24h = now - timedelta(hours=24)
            last_hour = now - timedelta(hours=1)
            
            # Count alerts by timeframe
            recent_alerts = [
                a for a in self.alerts 
                if datetime.fromisoformat(a["timestamp"].replace('Z', '+00:00').replace('+00:00', '')) > last_24h
            ]
            
            hourly_alerts = [
                a for a in recent_alerts 
                if datetime.fromisoformat(a["timestamp"].replace('Z', '+00:00').replace('+00:00', '')) > last_hour
            ]
            
            # Count by severity
            severity_counts = {}
            for alert in recent_alerts:
                severity = alert["severity"]
                severity_counts[severity] = severity_counts.get(severity, 0) + 1
            
            # Count by type
            type_counts = {}
            for alert in recent_alerts:
                alert_type = alert["type"]
                type_counts[alert_type] = type_counts.get(alert_type, 0) + 1
            
            # Count by status
            status_counts = {}
            for alert in self.alerts:
                status = alert["status"]
                status_counts[status] = status_counts.get(status, 0) + 1
            
            return {
                "total_alerts": len(self.alerts),
                "alerts_last_24h": len(recent_alerts),
                "alerts_last_hour": len(hourly_alerts),
                "severity_distribution": severity_counts,
                "type_distribution": type_counts,
                "status_distribution": status_counts,
                "last_updated": now.isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to get alert statistics: {e}")
            return {}
    
    def register_alert_handler(self, alert_type: str, handler_func):
        """Register custom alert handler for specific alert types"""
        self.alert_handlers[alert_type] = handler_func
        logger.info(f"Registered custom handler for alert type: {alert_type}")
    
    async def clear_old_alerts(self, days: int = 30):
        """Clear alerts older than specified days"""
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            original_count = len(self.alerts)
            self.alerts = [
                alert for alert in self.alerts
                if datetime.fromisoformat(alert["created_at"]) > cutoff_date
            ]
            
            cleared_count = original_count - len(self.alerts)
            if cleared_count > 0:
                logger.info(f"Cleared {cleared_count} old alerts")
            
            return cleared_count
            
        except Exception as e:
            logger.error(f"Failed to clear old alerts: {e}")
            return 0