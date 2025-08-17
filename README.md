# Defensive Cybersecurity Platform

A comprehensive network security monitoring and threat detection platform designed for defensive cybersecurity operations. This platform provides real-time network monitoring, security alert management, and incident response capabilities.

## 🛡️ Security Notice

**This platform is designed exclusively for DEFENSIVE cybersecurity purposes:**
- Network security monitoring and threat detection
- Authorized security assessments of your own networks
- Educational cybersecurity research and training
- Incident response and forensics support

**DO NOT use this platform for:**
- Unauthorized network scanning or penetration testing
- Any form of malicious activity or attacks
- Testing on networks you do not own or lack permission to monitor

## 🚀 Features

### Core Capabilities
- **Real-time Network Monitoring**: Continuous monitoring of network traffic for suspicious activities
- **Threat Detection**: Automated detection of common attack patterns (ARP spoofing, port scans, DNS anomalies)
- **Alert Management**: Comprehensive alert system with severity classification and incident tracking
- **Security Dashboard**: Interactive web interface for security monitoring and management
- **Incident Response**: Built-in tools for security incident investigation and response

### Technical Features
- **Python Backend**: FastAPI-based REST API with asyncio for high performance
- **React Frontend**: Modern web dashboard with real-time updates
- **SQLite Database**: Persistent storage for alerts, events, and configurations
- **Network Discovery**: Authorized network device discovery and monitoring
- **Threat Intelligence**: Integration-ready threat indicator management

## 📋 Requirements

### System Requirements
- **Python**: 3.8 or higher
- **Node.js**: 16 or higher
- **Operating System**: Windows 10/11, Linux, or macOS
- **Memory**: Minimum 4GB RAM recommended
- **Storage**: 1GB free space for logs and database

### Network Requirements
- Administrative privileges for network monitoring
- Access to network interfaces for packet capture
- Firewall exceptions for ports 8000 (backend) and 3000 (frontend)

## 🔧 Installation

### Quick Setup
1. **Clone or download this repository**
2. **Run the automated setup:**
   ```bash
   python scripts/setup.py
   ```
3. **Start the platform:**
   ```bash
   scripts/start.bat  # Windows
   # or
   bash scripts/start.sh  # Linux/macOS
   ```

### Manual Installation

#### Backend Setup
```bash
cd backend
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate

pip install -r requirements.txt
```

#### Frontend Setup
```bash
cd frontend
npm install
npm run build
```

## 🏃 Running the Platform

### Using Start Scripts
- **Windows**: Double-click `scripts/start.bat` or run from command line
- **Linux/macOS**: Run `bash scripts/start.sh`

### Manual Start
1. **Start Backend API:**
   ```bash
   cd backend
   python main.py
   ```
   Backend will be available at: http://localhost:8000

2. **Start Frontend Dashboard:**
   ```bash
   cd frontend
   npm run start
   ```
   Dashboard will be available at: http://localhost:3000

## 🖥️ Using the Dashboard

### Main Interface
- **Overview**: System status, alert summary, and key metrics
- **Alerts**: Security alert management and incident tracking
- **Network**: Network device discovery and monitoring status
- **Events**: Security event analysis and threat intelligence

### Key Functions
1. **Monitor System Status**: View real-time platform health and monitoring status
2. **Manage Security Alerts**: Review, acknowledge, and close security alerts
3. **Network Discovery**: Discover and monitor devices on authorized networks
4. **Incident Response**: Investigate security events and track response actions

## 🧪 Testing

### Run Backend Tests
```bash
cd backend
pytest tests/ -v
```

### Run Frontend Linting
```bash
cd frontend
npm run lint
```

### Test Coverage
The test suite includes:
- Alert management functionality
- API endpoint validation
- Network monitoring components
- Database operations
- Frontend component testing

## 📁 Project Structure

```
cyber-project/
├── backend/                 # Python FastAPI backend
│   ├── api/                # REST API endpoints
│   ├── services/           # Core monitoring services
│   ├── database/           # Database models and operations
│   ├── tests/              # Backend test suite
│   └── main.py             # Application entry point
├── frontend/               # React.js frontend
│   ├── components/         # UI components
│   ├── pages/              # Next.js pages
│   ├── utils/              # Utilities and API client
│   └── package.json        # Node.js dependencies
├── scripts/                # Deployment and setup scripts
│   ├── setup.py            # Automated setup script
│   └── start.bat           # Platform startup script
└── docs/                   # Documentation
```

## 🔒 Security Considerations

### Platform Security
- All network monitoring is performed passively where possible
- Database contains only non-sensitive monitoring data
- No credentials or sensitive information are stored in logs
- All components run with minimal required privileges

### Network Security
- Only monitors authorized networks (your own networks)
- Provides defensive security capabilities only
- Alerts on potential security threats for investigation
- Maintains audit logs of all security events

### Data Privacy
- No personal data collection or storage
- Network metadata only (IP addresses, MAC addresses, timestamps)
- Local storage only - no external data transmission
- User-controlled data retention policies

## 🛠️ Configuration

### Backend Configuration
- **Database**: SQLite database configuration in `database/database.py`
- **Network**: Monitoring interface selection in `services/network_monitor.py`
- **Alerts**: Alert thresholds and rules in `services/alert_manager.py`

### Frontend Configuration
- **API Endpoints**: Backend connection settings in `utils/api.ts`
- **Dashboard**: Display preferences and refresh intervals
- **Themes**: UI customization options

## 📊 Monitoring Capabilities

### Network Monitoring
- **ARP Spoofing Detection**: Identifies potential ARP poisoning attempts
- **Port Scan Detection**: Recognizes suspicious port scanning activity
- **DNS Monitoring**: Tracks DNS query patterns and anomalies
- **Device Discovery**: Maps network topology and device inventory

### Alert Types
- **HIGH**: Critical security threats requiring immediate attention
- **MEDIUM**: Suspicious activities warranting investigation
- **LOW**: Informational events for awareness and trending

### Event Logging
- **Security Events**: All detected threats and anomalies
- **Network Events**: Device discoveries and connectivity changes
- **System Events**: Platform operational status and health

## 🔧 Troubleshooting

### Common Issues
1. **Port Already in Use**: Ensure ports 8000 and 3000 are available
2. **Permission Denied**: Run with administrator/sudo privileges for network monitoring
3. **Dependencies Missing**: Re-run setup script or install manually
4. **Network Interface Access**: Verify network interface permissions

### Logs and Debugging
- **Backend Logs**: Check console output when running `python main.py`
- **Frontend Logs**: Check browser developer console for errors
- **Database Issues**: Verify SQLite file permissions and disk space

### Getting Help
1. Check the troubleshooting section above
2. Review log files for error messages
3. Verify all system requirements are met
4. Re-run the setup script to fix configuration issues

## 📚 API Documentation

### API Endpoints
Once the backend is running, visit http://localhost:8000/docs for interactive API documentation.

### Key Endpoints
- `GET /api/v1/status` - System status
- `GET /api/v1/alerts` - Security alerts
- `GET /api/v1/network/devices` - Network devices
- `GET /api/v1/dashboard/summary` - Dashboard metrics

## 🤝 Contributing

This is a defensive cybersecurity platform. Contributions should focus on:
- Improving threat detection capabilities
- Enhancing security monitoring features
- Better incident response tools
- Documentation and educational content

## 📄 License

This project is provided for educational and defensive cybersecurity purposes. Use responsibly and only on networks you own or have explicit permission to monitor.

## ⚠️ Disclaimer

This platform is designed for defensive cybersecurity and educational purposes only. Users are responsible for ensuring compliance with all applicable laws and regulations. The developers assume no liability for misuse of this software.

---

**Remember**: Always use cybersecurity tools responsibly and ethically. This platform is designed to help protect networks, not to harm them.