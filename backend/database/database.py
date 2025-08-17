#!/usr/bin/env python3
"""
Database Configuration and Models
SQLite database for storing security alerts, configurations, and logs.
"""

import sqlite3
import asyncio
import logging
from typing import Dict, List, Optional
from datetime import datetime
import json
import os

logger = logging.getLogger(__name__)

DATABASE_PATH = "security_platform.db"

class DatabaseManager:
    """
    Manages SQLite database operations for the security platform.
    """
    
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        self.connection = None
    
    async def init_database(self):
        """Initialize database and create tables"""
        try:
            logger.info("Initializing database...")
            
            # Create database file if it doesn't exist
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row  # Enable dict-like access
            
            # Create tables
            await self._create_tables()
            
            logger.info("Database initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise
    
    async def _create_tables(self):
        """Create database tables"""
        try:
            cursor = self.connection.cursor()
            
            # Alerts table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS alerts (
                    id TEXT PRIMARY KEY,
                    type TEXT NOT NULL,
                    message TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'OPEN',
                    metadata TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Network devices table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS network_devices (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ip_address TEXT UNIQUE NOT NULL,
                    mac_address TEXT,
                    hostname TEXT,
                    device_type TEXT,
                    first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status TEXT DEFAULT 'ACTIVE'
                )
            ''')
            
            # Security events table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS security_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,
                    source_ip TEXT,
                    destination_ip TEXT,
                    source_port INTEGER,
                    destination_port INTEGER,
                    protocol TEXT,
                    description TEXT,
                    severity TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    raw_data TEXT
                )
            ''')
            
            # Configuration table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS configuration (
                    key TEXT PRIMARY KEY,
                    value TEXT,
                    description TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Audit log table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS audit_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    action TEXT NOT NULL,
                    user_id TEXT,
                    resource_type TEXT,
                    resource_id TEXT,
                    details TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create indexes for better performance
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_alerts_created_at ON alerts(created_at)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_alerts_severity ON alerts(severity)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_alerts_status ON alerts(status)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_devices_ip ON network_devices(ip_address)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_events_timestamp ON security_events(timestamp)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_events_type ON security_events(event_type)')
            
            self.connection.commit()
            logger.info("Database tables created successfully")
            
        except Exception as e:
            logger.error(f"Failed to create tables: {e}")
            raise
    
    async def insert_alert(self, alert_data: Dict) -> bool:
        """Insert new alert into database"""
        try:
            cursor = self.connection.cursor()
            
            cursor.execute('''
                INSERT INTO alerts (id, type, message, severity, status, metadata, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                alert_data['id'],
                alert_data['type'],
                alert_data['message'],
                alert_data['severity'],
                alert_data.get('status', 'OPEN'),
                json.dumps(alert_data.get('metadata', {})),
                alert_data.get('created_at', datetime.now().isoformat()),
                alert_data.get('updated_at', datetime.now().isoformat())
            ))
            
            self.connection.commit()
            return True
            
        except Exception as e:
            logger.error(f"Failed to insert alert: {e}")
            return False
    
    async def get_alerts(self, limit: int = 50, severity: Optional[str] = None, 
                        status: Optional[str] = None) -> List[Dict]:
        """Get alerts from database with optional filtering"""
        try:
            cursor = self.connection.cursor()
            
            query = "SELECT * FROM alerts WHERE 1=1"
            params = []
            
            if severity:
                query += " AND severity = ?"
                params.append(severity)
            
            if status:
                query += " AND status = ?"
                params.append(status)
            
            query += " ORDER BY created_at DESC LIMIT ?"
            params.append(limit)
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            alerts = []
            for row in rows:
                alert = dict(row)
                # Parse JSON metadata
                if alert['metadata']:
                    alert['metadata'] = json.loads(alert['metadata'])
                alerts.append(alert)
            
            return alerts
            
        except Exception as e:
            logger.error(f"Failed to get alerts: {e}")
            return []
    
    async def update_alert_status(self, alert_id: str, status: str) -> bool:
        """Update alert status in database"""
        try:
            cursor = self.connection.cursor()
            
            cursor.execute('''
                UPDATE alerts 
                SET status = ?, updated_at = ?
                WHERE id = ?
            ''', (status, datetime.now().isoformat(), alert_id))
            
            self.connection.commit()
            return cursor.rowcount > 0
            
        except Exception as e:
            logger.error(f"Failed to update alert status: {e}")
            return False
    
    async def insert_network_device(self, device_data: Dict) -> bool:
        """Insert or update network device information"""
        try:
            cursor = self.connection.cursor()
            
            # Try to update first
            cursor.execute('''
                UPDATE network_devices 
                SET mac_address = ?, hostname = ?, device_type = ?, last_seen = ?, status = ?
                WHERE ip_address = ?
            ''', (
                device_data.get('mac_address'),
                device_data.get('hostname'),
                device_data.get('device_type'),
                datetime.now().isoformat(),
                device_data.get('status', 'ACTIVE'),
                device_data['ip_address']
            ))
            
            # If no rows updated, insert new device
            if cursor.rowcount == 0:
                cursor.execute('''
                    INSERT INTO network_devices (ip_address, mac_address, hostname, device_type, status)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    device_data['ip_address'],
                    device_data.get('mac_address'),
                    device_data.get('hostname'),
                    device_data.get('device_type'),
                    device_data.get('status', 'ACTIVE')
                ))
            
            self.connection.commit()
            return True
            
        except Exception as e:
            logger.error(f"Failed to insert/update network device: {e}")
            return False
    
    async def get_network_devices(self) -> List[Dict]:
        """Get all network devices from database"""
        try:
            cursor = self.connection.cursor()
            
            cursor.execute('''
                SELECT * FROM network_devices 
                ORDER BY last_seen DESC
            ''')
            
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to get network devices: {e}")
            return []
    
    async def insert_security_event(self, event_data: Dict) -> bool:
        """Insert security event into database"""
        try:
            cursor = self.connection.cursor()
            
            cursor.execute('''
                INSERT INTO security_events (
                    event_type, source_ip, destination_ip, source_port, 
                    destination_port, protocol, description, severity, raw_data
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                event_data['event_type'],
                event_data.get('source_ip'),
                event_data.get('destination_ip'),
                event_data.get('source_port'),
                event_data.get('destination_port'),
                event_data.get('protocol'),
                event_data.get('description'),
                event_data.get('severity'),
                json.dumps(event_data.get('raw_data', {}))
            ))
            
            self.connection.commit()
            return True
            
        except Exception as e:
            logger.error(f"Failed to insert security event: {e}")
            return False
    
    async def get_security_events(self, limit: int = 100) -> List[Dict]:
        """Get security events from database"""
        try:
            cursor = self.connection.cursor()
            
            cursor.execute('''
                SELECT * FROM security_events 
                ORDER BY timestamp DESC 
                LIMIT ?
            ''', (limit,))
            
            rows = cursor.fetchall()
            
            events = []
            for row in rows:
                event = dict(row)
                # Parse JSON raw_data
                if event['raw_data']:
                    event['raw_data'] = json.loads(event['raw_data'])
                events.append(event)
            
            return events
            
        except Exception as e:
            logger.error(f"Failed to get security events: {e}")
            return []
    
    async def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")

# Global database manager instance
db_manager = DatabaseManager()

async def init_database():
    """Initialize the global database manager"""
    await db_manager.init_database()