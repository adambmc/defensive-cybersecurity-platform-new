#!/usr/bin/env python3
"""
API Routes for Defensive Cybersecurity Platform
Provides REST endpoints for frontend communication.
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

# Global references to services (will be set by main.py)
network_monitor = None
alert_manager = None

def set_services(nm, am):
    """Set service references for API routes"""
    global network_monitor, alert_manager
    network_monitor = nm
    alert_manager = am

@router.get("/status")
async def get_system_status():
    """Get overall system status"""
    try:
        status = {
            "system": "active",
            "services": {
                "network_monitor": network_monitor.is_running if network_monitor else False,
                "alert_manager": alert_manager is not None,
            },
            "timestamp": "2024-01-01T00:00:00"  # Will be replaced with actual timestamp
        }
        
        if network_monitor:
            network_status = await network_monitor.get_network_status()
            status["network"] = network_status
        
        return status
        
    except Exception as e:
        logger.error(f"Failed to get system status: {e}")
        raise HTTPException(status_code=500, detail="Failed to get system status")

@router.get("/alerts")
async def get_alerts(
    limit: int = Query(50, description="Maximum number of alerts to return"),
    severity: Optional[str] = Query(None, description="Filter by severity (LOW, MEDIUM, HIGH)"),
    status: Optional[str] = Query(None, description="Filter by status (OPEN, ACKNOWLEDGED, CLOSED)")
):
    """Get security alerts with optional filtering"""
    try:
        if not alert_manager:
            raise HTTPException(status_code=503, detail="Alert manager not available")
        
        alerts = await alert_manager.get_alerts(limit=limit, severity=severity, status=status)
        return {
            "alerts": alerts,
            "count": len(alerts),
            "filters": {
                "severity": severity,
                "status": status,
                "limit": limit
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get alerts: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve alerts")

@router.get("/alerts/{alert_id}")
async def get_alert_by_id(alert_id: str):
    """Get specific alert by ID"""
    try:
        if not alert_manager:
            raise HTTPException(status_code=503, detail="Alert manager not available")
        
        alert = await alert_manager.get_alert_by_id(alert_id)
        if not alert:
            raise HTTPException(status_code=404, detail="Alert not found")
        
        return alert
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get alert {alert_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve alert")

@router.patch("/alerts/{alert_id}")
async def update_alert_status(
    alert_id: str, 
    status_data: Dict[str, str]
):
    """Update alert status"""
    try:
        if not alert_manager:
            raise HTTPException(status_code=503, detail="Alert manager not available")
        
        status = status_data.get("status")
        notes = status_data.get("notes")
        
        if not status:
            raise HTTPException(status_code=400, detail="Status is required")
        
        if status not in ["OPEN", "ACKNOWLEDGED", "CLOSED"]:
            raise HTTPException(status_code=400, detail="Invalid status value")
        
        success = await alert_manager.update_alert_status(alert_id, status, notes)
        if not success:
            raise HTTPException(status_code=404, detail="Alert not found")
        
        return {"message": "Alert status updated successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update alert {alert_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to update alert")

@router.get("/alerts/statistics")
async def get_alert_statistics():
    """Get alert statistics and metrics"""
    try:
        if not alert_manager:
            raise HTTPException(status_code=503, detail="Alert manager not available")
        
        stats = await alert_manager.get_alert_statistics()
        return stats
        
    except Exception as e:
        logger.error(f"Failed to get alert statistics: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve alert statistics")

@router.get("/network/status")
async def get_network_status():
    """Get network monitoring status"""
    try:
        if not network_monitor:
            raise HTTPException(status_code=503, detail="Network monitor not available")
        
        status = await network_monitor.get_network_status()
        return status
        
    except Exception as e:
        logger.error(f"Failed to get network status: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve network status")

@router.get("/network/devices")
async def get_network_devices():
    """Get discovered network devices"""
    try:
        if not network_monitor:
            raise HTTPException(status_code=503, detail="Network monitor not available")
        
        devices = await network_monitor.get_network_devices()
        return {
            "devices": devices,
            "count": len(devices)
        }
        
    except Exception as e:
        logger.error(f"Failed to get network devices: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve network devices")

@router.post("/network/scan")
async def trigger_network_scan():
    """Trigger a manual network scan (defensive only)"""
    try:
        if not network_monitor:
            raise HTTPException(status_code=503, detail="Network monitor not available")
        
        # This would trigger a defensive network discovery
        # Only scanning authorized networks for security assessment
        
        return {
            "message": "Network scan initiated",
            "note": "Scanning authorized networks only for security assessment"
        }
        
    except Exception as e:
        logger.error(f"Failed to trigger network scan: {e}")
        raise HTTPException(status_code=500, detail="Failed to initiate network scan")

@router.get("/security/events")
async def get_security_events(
    limit: int = Query(100, description="Maximum number of events to return"),
    event_type: Optional[str] = Query(None, description="Filter by event type")
):
    """Get security events"""
    try:
        # This would return security events from database
        # Placeholder implementation
        
        events = [
            {
                "id": 1,
                "event_type": "NETWORK_SCAN_DETECTED",
                "source_ip": "192.168.1.100",
                "description": "Potential network scan detected",
                "severity": "MEDIUM",
                "timestamp": "2024-01-01T12:00:00Z"
            }
        ]
        
        if event_type:
            events = [e for e in events if e["event_type"] == event_type]
        
        return {
            "events": events[:limit],
            "count": len(events[:limit])
        }
        
    except Exception as e:
        logger.error(f"Failed to get security events: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve security events")

@router.get("/threats/indicators")
async def get_threat_indicators():
    """Get threat intelligence indicators"""
    try:
        # This would return known threat indicators
        # Placeholder implementation for threat intelligence
        
        indicators = [
            {
                "type": "ip",
                "value": "192.168.1.254",
                "description": "Suspicious IP detected in ARP spoofing attempt",
                "severity": "HIGH",
                "last_seen": "2024-01-01T12:00:00Z"
            }
        ]
        
        return {
            "indicators": indicators,
            "count": len(indicators)
        }
        
    except Exception as e:
        logger.error(f"Failed to get threat indicators: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve threat indicators")

@router.get("/dashboard/summary")
async def get_dashboard_summary():
    """Get dashboard summary with key metrics"""
    try:
        summary = {
            "system_status": "ACTIVE",
            "active_alerts": 0,
            "network_devices": 0,
            "recent_threats": 0,
            "monitoring_status": "ACTIVE" if network_monitor and network_monitor.is_running else "INACTIVE"
        }
        
        # Get alert statistics if available
        if alert_manager:
            alert_stats = await alert_manager.get_alert_statistics()
            summary["active_alerts"] = alert_stats.get("status_distribution", {}).get("OPEN", 0)
            summary["recent_threats"] = alert_stats.get("alerts_last_24h", 0)
        
        # Get network device count if available
        if network_monitor:
            devices = await network_monitor.get_network_devices()
            summary["network_devices"] = len(devices)
        
        return summary
        
    except Exception as e:
        logger.error(f"Failed to get dashboard summary: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve dashboard summary")