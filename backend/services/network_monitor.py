#!/usr/bin/env python3
"""
Network Monitor Service
Monitors network traffic for suspicious activities and security threats.
"""

import asyncio
import logging
import psutil
import ipaddress
from typing import Dict, List, Optional
from scapy.all import ARP, sniff, Ether, get_if_list, get_if_addr
from datetime import datetime, timedelta
import threading
import time

logger = logging.getLogger(__name__)

class NetworkMonitor:
    """
    Network monitoring service that detects suspicious network activities.
    Focuses on defensive monitoring and threat detection.
    """
    
    def __init__(self, alert_manager):
        self.alert_manager = alert_manager
        self.is_running = False
        self.monitor_thread = None
        self.arp_table = {}  # Store legitimate ARP entries
        self.dns_queries = {}  # Track DNS query patterns
        self.port_scan_attempts = {}  # Track potential port scans
        self.network_interfaces = []
        self.monitoring_network = None
        
    async def start(self):
        """Start network monitoring services"""
        try:
            logger.info("Starting network monitoring...")
            
            # Get network interfaces
            self.network_interfaces = get_if_list()
            logger.info(f"Available network interfaces: {self.network_interfaces}")
            
            # Detect monitoring network
            await self._detect_network()
            
            # Initialize baseline ARP table
            await self._initialize_arp_baseline()
            
            self.is_running = True
            
            # Start monitoring in background thread
            self.monitor_thread = threading.Thread(target=self._monitor_network, daemon=True)
            self.monitor_thread.start()
            
            logger.info("Network monitoring started successfully")
            
        except Exception as e:
            logger.error(f"Failed to start network monitoring: {e}")
            raise
    
    async def stop(self):
        """Stop network monitoring services"""
        logger.info("Stopping network monitoring...")
        self.is_running = False
        
        if self.monitor_thread and self.monitor_thread.is_alive():
            self.monitor_thread.join(timeout=5)
        
        logger.info("Network monitoring stopped")
    
    async def _detect_network(self):
        """Detect the network segment to monitor"""
        try:
            # Get default gateway and network
            for interface_name in psutil.net_if_addrs():
                addresses = psutil.net_if_addrs()[interface_name]
                for addr in addresses:
                    if addr.family == 2:  # IPv4
                        ip = ipaddress.IPv4Address(addr.address)
                        if not ip.is_loopback and not ip.is_link_local:
                            # Calculate network
                            network = ipaddress.IPv4Network(f"{addr.address}/{addr.netmask}", strict=False)
                            self.monitoring_network = network
                            logger.info(f"Monitoring network: {network}")
                            return
                            
        except Exception as e:
            logger.error(f"Failed to detect network: {e}")
            # Default to common private network
            self.monitoring_network = ipaddress.IPv4Network("192.168.1.0/24")
    
    async def _initialize_arp_baseline(self):
        """Initialize baseline ARP table for comparison"""
        try:
            # Get current ARP table from system
            for interface in psutil.net_if_addrs():
                self.arp_table[interface] = {}
            
            logger.info("ARP baseline initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize ARP baseline: {e}")
    
    def _monitor_network(self):
        """Main monitoring loop (runs in background thread)"""
        logger.info("Network monitoring loop started")
        
        while self.is_running:
            try:
                # Monitor ARP traffic for spoofing attempts
                self._monitor_arp_traffic()
                
                # Monitor for port scan attempts
                self._monitor_port_scans()
                
                # Monitor DNS queries for anomalies
                self._monitor_dns_traffic()
                
                # Sleep to prevent excessive CPU usage
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                time.sleep(5)  # Wait before retrying
    
    def _monitor_arp_traffic(self):
        """Monitor ARP traffic for potential spoofing attempts"""
        try:
            def arp_monitor(packet):
                if packet.haslayer(ARP):
                    arp_packet = packet[ARP]
                    
                    # Check for ARP replies (potential spoofing)
                    if arp_packet.op == 2:  # ARP reply
                        src_ip = arp_packet.psrc
                        src_mac = arp_packet.hwsrc
                        
                        # Check if this IP was seen with different MAC
                        if src_ip in self.arp_table:
                            if self.arp_table[src_ip] != src_mac:
                                # Potential ARP spoofing detected
                                self._create_alert(
                                    "ARP_SPOOFING_DETECTED",
                                    f"Potential ARP spoofing: {src_ip} changed MAC from {self.arp_table[src_ip]} to {src_mac}",
                                    "HIGH",
                                    {"source_ip": src_ip, "old_mac": self.arp_table[src_ip], "new_mac": src_mac}
                                )
                        
                        # Update ARP table
                        self.arp_table[src_ip] = src_mac
            
            # Sniff for a short duration to avoid blocking
            sniff(prn=arp_monitor, filter="arp", timeout=1, store=0)
            
        except Exception as e:
            logger.debug(f"ARP monitoring error: {e}")
    
    def _monitor_port_scans(self):
        """Monitor for potential port scanning attempts"""
        try:
            # Get network connections
            connections = psutil.net_connections(kind='inet')
            
            # Track connection attempts by source IP
            current_time = datetime.now()
            
            for conn in connections:
                if conn.raddr and conn.status == 'SYN_SENT':
                    src_ip = conn.raddr.ip
                    
                    # Count connections from same IP
                    if src_ip not in self.port_scan_attempts:
                        self.port_scan_attempts[src_ip] = []
                    
                    self.port_scan_attempts[src_ip].append(current_time)
                    
                    # Remove old entries (older than 1 minute)
                    self.port_scan_attempts[src_ip] = [
                        t for t in self.port_scan_attempts[src_ip] 
                        if current_time - t < timedelta(minutes=1)
                    ]
                    
                    # Check for potential port scan (many connections in short time)
                    if len(self.port_scan_attempts[src_ip]) > 10:
                        self._create_alert(
                            "PORT_SCAN_DETECTED",
                            f"Potential port scan from {src_ip}: {len(self.port_scan_attempts[src_ip])} connections in 1 minute",
                            "MEDIUM",
                            {"source_ip": src_ip, "connection_count": len(self.port_scan_attempts[src_ip])}
                        )
                        
                        # Reset counter to avoid spam
                        self.port_scan_attempts[src_ip] = []
            
        except Exception as e:
            logger.debug(f"Port scan monitoring error: {e}")
    
    def _monitor_dns_traffic(self):
        """Monitor DNS traffic for anomalies"""
        try:
            def dns_monitor(packet):
                # Basic DNS monitoring - can be expanded
                if packet.haslayer('DNS'):
                    # Track DNS queries
                    pass
            
            # Sniff DNS traffic briefly
            sniff(prn=dns_monitor, filter="port 53", timeout=1, store=0)
            
        except Exception as e:
            logger.debug(f"DNS monitoring error: {e}")
    
    def _create_alert(self, alert_type: str, message: str, severity: str, metadata: Dict):
        """Create security alert"""
        try:
            alert_data = {
                "type": alert_type,
                "message": message,
                "severity": severity,
                "timestamp": datetime.now().isoformat(),
                "metadata": metadata
            }
            
            if self.alert_manager:
                asyncio.create_task(self.alert_manager.create_alert(alert_data))
            
            logger.warning(f"Security Alert [{severity}]: {message}")
            
        except Exception as e:
            logger.error(f"Failed to create alert: {e}")
    
    async def get_network_status(self) -> Dict:
        """Get current network monitoring status"""
        return {
            "is_running": self.is_running,
            "monitoring_network": str(self.monitoring_network) if self.monitoring_network else None,
            "interfaces": self.network_interfaces,
            "arp_entries": len(self.arp_table),
            "monitored_ips": list(self.port_scan_attempts.keys())[-10:],  # Last 10 IPs
        }
    
    async def get_network_devices(self) -> List[Dict]:
        """Get discovered network devices (defensive reconnaissance)"""
        devices = []
        
        try:
            if self.monitoring_network:
                for ip_str, mac in self.arp_table.items():
                    try:
                        ip = ipaddress.IPv4Address(ip_str)
                        if ip in self.monitoring_network:
                            devices.append({
                                "ip": ip_str,
                                "mac": mac,
                                "last_seen": datetime.now().isoformat(),
                                "status": "active"
                            })
                    except:
                        continue
        
        except Exception as e:
            logger.error(f"Failed to get network devices: {e}")
        
        return devices