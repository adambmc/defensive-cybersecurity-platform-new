#!/usr/bin/env python3
"""
Defensive Cybersecurity Platform - Main Application
This application provides network security monitoring and threat detection capabilities.
"""

import asyncio
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from services.network_monitor import NetworkMonitor
from services.alert_manager import AlertManager
from api.routes import router, set_services
from database.database import init_database

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global instances
network_monitor = None
alert_manager = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global network_monitor, alert_manager
    
    # Startup
    logger.info("Starting Defensive Cybersecurity Platform...")
    
    # Initialize database
    await init_database()
    
    # Initialize services
    alert_manager = AlertManager()
    network_monitor = NetworkMonitor(alert_manager)
    
    # Set services for API routes
    set_services(network_monitor, alert_manager)
    
    # Start monitoring services
    await network_monitor.start()
    
    logger.info("Platform started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down platform...")
    if network_monitor:
        await network_monitor.stop()
    logger.info("Platform shutdown complete")

# Create FastAPI application
app = FastAPI(
    title="Defensive Cybersecurity Platform",
    description="Network security monitoring and threat detection system",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Next.js frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api/v1")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Defensive Cybersecurity Platform API", "status": "active"}

@app.get("/health")
async def health_check():
    """Detailed health check"""
    status = {
        "api": "healthy",
        "network_monitor": "active" if network_monitor and network_monitor.is_running else "inactive",
        "alert_manager": "active" if alert_manager else "inactive"
    }
    return status

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)