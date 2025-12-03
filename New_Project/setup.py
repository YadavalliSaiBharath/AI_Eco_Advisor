#!/usr/bin/env python3
"""
Setup script for AI Eco-Advisor
Installs dependencies and prepares the environment
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed:")
        print(e.stderr)
        return False

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 6:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} is not compatible")
        print("   Minimum required: Python 3.6")
        return False

def install_requirements():
    """Install Python requirements"""
    requirements_file = Path("requirements.txt")
    if requirements_file.exists():
        return run_command("pip install -r requirements.txt", "Installing Python dependencies")
    else:
        print("⚠️  requirements.txt not found, installing minimal dependencies...")
        # Install core dependencies that enhance the experience
        core_deps = ["rich", "pandas", "plotly", "streamlit"]
        return run_command(f"pip install {' '.join(core_deps)}", "Installing core dependencies")

def create_directories():
    """Create necessary directories"""
    dirs = ["exports", "logs"]
    for dir_name in dirs:
        Path(dir_name).mkdir(exist_ok=True)
    print("✅ Directories created")

def test_installation():
    """Test if installation was successful"""
    try:
        import sqlite3
        import json
        import datetime
        print("✅ Core modules available")

        # Test optional modules
        optional_modules = ["rich", "pandas", "plotly", "streamlit"]
        for module in optional_modules:
            try:
                __import__(module)
                print(f"✅ {module} available")
            except ImportError:
                print(f"⚠️  {module} not available (optional)")

        return True
    except ImportError as e:
        print(f"❌ Missing required module: {e}")
        return False

def main():
    print("🌱 AI Eco-Advisor Setup")
    print("="*40)

    # Check Python version
    if not check_python_version():
        sys.exit(1)

    # Install requirements
    if not install_requirements():
        print("⚠️  Some dependencies failed to install, but continuing...")

    # Create directories
    create_directories()

    # Test installation
    if test_installation():
        print("\n🎉 Setup completed successfully!")
        print("\n🚀 To run the application:")
        print("   Terminal: python eco_advisor.py")
        print("   Web App:  python web_dashboard.py")
        print("\n📚 For help, run: python eco_advisor.py and select option 6")
    else:
        print("\n❌ Setup encountered issues. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main()



