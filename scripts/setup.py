#!/usr/bin/env python3
"""
Setup script for Defensive Cybersecurity Platform
Handles initial setup, dependency installation, and configuration.
"""

import os
import sys
import subprocess
import platform
import shutil
from pathlib import Path

class PlatformSetup:
    """Setup handler for the cybersecurity platform"""
    
    def __init__(self):
        self.script_dir = Path(__file__).parent
        self.project_root = self.script_dir.parent
        self.backend_dir = self.project_root / "backend"
        self.frontend_dir = self.project_root / "frontend"
        
    def check_requirements(self):
        """Check system requirements"""
        print("🔍 Checking system requirements...")
        
        # Check Python version
        if sys.version_info < (3, 8):
            print("❌ Python 3.8 or higher required")
            return False
        print(f"✅ Python {sys.version.split()[0]} found")
        
        # Check Node.js
        try:
            result = subprocess.run(["node", "--version"], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                node_version = result.stdout.strip()
                print(f"✅ Node.js {node_version} found")
            else:
                print("❌ Node.js not found. Please install Node.js 16 or higher")
                return False
        except FileNotFoundError:
            print("❌ Node.js not found. Please install Node.js 16 or higher")
            return False
        
        # Check npm
        try:
            result = subprocess.run(["npm", "--version"], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                npm_version = result.stdout.strip()
                print(f"✅ npm {npm_version} found")
            else:
                print("❌ npm not found")
                return False
        except FileNotFoundError:
            print("❌ npm not found")
            return False
        
        return True
    
    def setup_backend(self):
        """Set up Python backend"""
        print("\n🐍 Setting up Python backend...")
        
        os.chdir(self.backend_dir)
        
        # Create virtual environment if it doesn't exist
        venv_path = self.backend_dir / "venv"
        if not venv_path.exists():
            print("Creating Python virtual environment...")
            subprocess.run([sys.executable, "-m", "venv", "venv"], check=True)
        
        # Determine activation script based on platform
        if platform.system() == "Windows":
            activate_script = venv_path / "Scripts" / "activate.bat"
            pip_path = venv_path / "Scripts" / "pip.exe"
        else:
            activate_script = venv_path / "bin" / "activate"
            pip_path = venv_path / "bin" / "pip"
        
        # Install dependencies
        print("Installing Python dependencies...")
        subprocess.run([str(pip_path), "install", "-r", "requirements.txt"], check=True)
        
        print("✅ Backend setup complete")
    
    def setup_frontend(self):
        """Set up Node.js frontend"""
        print("\n⚛️  Setting up Node.js frontend...")
        
        os.chdir(self.frontend_dir)
        
        # Install dependencies
        if not (self.frontend_dir / "node_modules").exists():
            print("Installing Node.js dependencies...")
            subprocess.run(["npm", "install"], check=True)
        
        # Run security audit
        print("Running security audit...")
        try:
            result = subprocess.run(["npm", "audit"], capture_output=True, text=True)
            if "0 vulnerabilities" in result.stdout:
                print("✅ No security vulnerabilities found")
            else:
                print("⚠️  Security vulnerabilities detected, attempting to fix...")
                subprocess.run(["npm", "audit", "fix"], check=True)
                print("✅ Security vulnerabilities fixed")
        except Exception as e:
            print(f"⚠️  Could not run security audit: {e}")
        
        print("✅ Frontend setup complete")
    
    def run_tests(self):
        """Run test suite"""
        print("\n🧪 Running tests...")
        
        # Test backend
        os.chdir(self.backend_dir)
        venv_path = self.backend_dir / "venv"
        
        if platform.system() == "Windows":
            pytest_path = venv_path / "Scripts" / "pytest.exe"
        else:
            pytest_path = venv_path / "bin" / "pytest"
        
        try:
            print("Running backend tests...")
            result = subprocess.run([str(pytest_path), "tests/", "-v"], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ Backend tests passed")
            else:
                print("⚠️  Some backend tests failed:")
                print(result.stdout)
                print(result.stderr)
        except Exception as e:
            print(f"⚠️  Could not run backend tests: {e}")
        
        # Test frontend (lint check)
        os.chdir(self.frontend_dir)
        try:
            print("Running frontend lint check...")
            result = subprocess.run(["npm", "run", "lint"], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ Frontend lint check passed")
            else:
                print("⚠️  Frontend lint check had issues:")
                print(result.stdout)
        except Exception as e:
            print(f"⚠️  Could not run frontend lint: {e}")
    
    def create_shortcuts(self):
        """Create desktop shortcuts (Windows only)"""
        if platform.system() != "Windows":
            return
        
        print("\n🔗 Creating desktop shortcuts...")
        
        try:
            import winshell
            from win32com.client import Dispatch
            
            desktop = winshell.desktop()
            
            # Create shortcut to start script
            shortcut_path = os.path.join(desktop, "Start Cybersecurity Platform.lnk")
            target = str(self.script_dir / "start.bat")
            
            shell = Dispatch('WScript.Shell')
            shortcut = shell.CreateShortCut(shortcut_path)
            shortcut.Targetpath = target
            shortcut.WorkingDirectory = str(self.script_dir)
            shortcut.IconLocation = target
            shortcut.save()
            
            print("✅ Desktop shortcut created")
            
        except ImportError:
            print("⚠️  Could not create shortcuts (winshell not available)")
        except Exception as e:
            print(f"⚠️  Could not create shortcuts: {e}")
    
    def display_completion_message(self):
        """Display setup completion message"""
        print("\n" + "="*50)
        print("🛡️  DEFENSIVE CYBERSECURITY PLATFORM SETUP COMPLETE")
        print("="*50)
        print("\n📚 Quick Start:")
        print("1. Run 'scripts/start.bat' to start all services")
        print("2. Open http://localhost:3000 in your browser")
        print("3. Backend API will be available at http://localhost:8000")
        print("\n🔧 Manual Start:")
        print("Backend: cd backend && python main.py")
        print("Frontend: cd frontend && npm run dev")
        print("\n🧪 Run Tests:")
        print("Backend: cd backend && pytest tests/")
        print("Frontend: cd frontend && npm run lint")
        print("\n⚠️  Important Security Notes:")
        print("- This platform is for DEFENSIVE security only")
        print("- Only use on networks you own or have permission to monitor")
        print("- Review all configurations before deployment")
        print("\n🆘 Support:")
        print("- Check logs in backend/ and frontend/ directories")
        print("- Ensure all required ports (8000, 3000) are available")
        print("- Run setup.py again if you encounter issues")
    
    def run_setup(self):
        """Run complete setup process"""
        print("🛡️  Defensive Cybersecurity Platform Setup")
        print("="*50)
        
        if not self.check_requirements():
            print("\n❌ Setup failed - requirements not met")
            return False
        
        try:
            self.setup_backend()
            self.setup_frontend()
            self.run_tests()
            self.create_shortcuts()
            self.display_completion_message()
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"\n❌ Setup failed during subprocess: {e}")
            return False
        except Exception as e:
            print(f"\n❌ Setup failed: {e}")
            return False

def main():
    """Main setup function"""
    setup = PlatformSetup()
    success = setup.run_setup()
    
    if success:
        input("\nPress Enter to exit...")
    else:
        input("\nSetup failed. Press Enter to exit...")
        sys.exit(1)

if __name__ == "__main__":
    main()