#!/usr/bin/env python3
"""
AI Eco-Advisor Unified Launcher
Automatically launches the best available interface
"""

import sys
import subprocess
import os
import platform
import webbrowser
import time
import threading

def check_dependencies():
    """Check if all required dependencies are available"""
    missing = []

    # Check core dependencies
    try:
        import sqlite3, json, datetime, collections, math, random, typing
    except ImportError as e:
        missing.append(f"Core Python modules: {e}")

    # Check optional dependencies
    optional_deps = {
        'rich': 'Enhanced terminal display',
        'pandas': 'Data analysis',
        'plotly': 'Charts',
        'streamlit': 'Web dashboard'
    }

    for dep, purpose in optional_deps.items():
        try:
            __import__(dep)
        except ImportError:
            missing.append(f"{dep} - {purpose}")

    return missing

def detect_platform():
    """Detect the platform and return interface recommendations"""
    system = platform.system().lower()
    is_windows = system == "windows"
    is_headless = os.environ.get('DISPLAY', '').lower() in ('', 'none', 'false')

    return {
        'system': system,
        'is_windows': is_windows,
        'is_headless': is_headless,
        'has_gui': not is_headless and not is_windows,  # Assume Windows terminal users prefer terminal
        'prefer_web': not is_windows  # Non-Windows users might prefer web
    }

def launch_terminal():
    """Launch terminal interface"""
    print("Launching Terminal Interface...")
    print("Type '7' to exit when done.")
    print("-" * 50)
    try:
        subprocess.run([sys.executable, "eco_advisor.py"])
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f"Error launching terminal: {e}")

def launch_web(port=8501):
    """Launch web dashboard with automatic port selection"""
    def is_port_available(port_num):
        """Check if a port is available"""
        import socket
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(('', port_num))
                return True
            except OSError:
                return False

    # Find an available port starting from the preferred one
    original_port = port
    while not is_port_available(port):
        print(f"Port {port} is in use, trying port {port + 1}...")
        port += 1
        if port > original_port + 10:  # Don't try more than 10 ports
            print("Could not find an available port. Please close other Streamlit instances.")
            return

    if port != original_port:
        print(f"Using port {port} instead of {original_port}")

    print("Launching Web Dashboard...")
    print(f"Opening http://localhost:{port} in your browser...")
    print("Press Ctrl+C to stop the server.")
    print("-" * 50)

    # REMOVED the open_browser thread -- rely on Streamlit's opener

    try:
        cmd = [sys.executable, "-m", "streamlit", "run", "web_dashboard.py", "--server.port", str(port)]
        subprocess.run(cmd, shell=True)
    except KeyboardInterrupt:
        print("\nWeb dashboard stopped")
    except Exception as e:
        print(f"Error launching web dashboard: {e}")

def show_menu():
    """Show interface selection menu"""
    print("AI Eco-Advisor Launcher")
    print("=" * 40)
    print("Choose your preferred interface:")
    print("1. Terminal Interface (works everywhere)")
    print("2. Web Dashboard (charts & modern UI)")
    print("3. Auto-select (recommended)")
    print("4. Check system status")
    print("5. Help")
    print("6. Exit")
    print("=" * 40)

    while True:
        try:
            choice = input("Select option (1-6): ").strip()

            if choice == "1":
                launch_terminal()
                break
            elif choice == "2":
                launch_web()
                break
            elif choice == "3":
                auto_launch()
                break
            elif choice == "4":
                show_system_info()
            elif choice == "5":
                show_help()
            elif choice == "6":
                print("Goodbye!")
                break
            else:
                print("Invalid choice. Please select 1-6.")
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")

def auto_launch():
    """Automatically select and launch the best interface"""
    platform_info = detect_platform()
    missing_deps = check_dependencies()

    print("Auto-selecting best interface...")
    print(f"   Detected: {platform_info['system'].title()}")

    # Check if web dashboard is available
    try:
        import streamlit
        web_available = True
    except ImportError:
        web_available = False

    # Decision logic
    if platform_info['is_windows']:
        # Windows users get terminal (better emoji support, simpler)
        print("   Windows detected - launching Terminal Interface")
        launch_terminal()
    elif web_available and platform_info['prefer_web']:
        # Non-Windows with web support - launch web
        print("   Web dashboard available - launching Web Interface")
        launch_web()
    elif web_available:
        # Web available but maybe headless - ask user
        print("   Multiple interfaces available")
        show_menu()
    else:
        # Only terminal available
        print("   Terminal interface only - launching Terminal")
        launch_terminal()

def show_system_info():
    """Show system information and dependency status"""
    print("\nSystem Information")
    print("=" * 40)

    platform_info = detect_platform()
    print(f"Operating System: {platform_info['system'].title()}")
    print(f"Platform: {platform.system()}")
    print(f"Python Version: {sys.version.split()[0]}")

    print(f"\nInterface Availability:")
    try:
        import streamlit
        print("   Web Dashboard: Available")
    except ImportError:
        print("   Web Dashboard: Not installed")

    print("   Terminal Interface: Always available")

    missing = check_dependencies()
    if missing:
        print(f"\nMissing Dependencies ({len(missing)}):")
        for dep in missing:
            print(f"   - {dep}")
        print("\nRun 'python setup.py' to install missing dependencies")
    else:
        print("\nAll dependencies installed")

    print("\n" + "=" * 40)
    input("Press Enter to continue...")

def show_help():
    """Show help information"""
    help_text = """
AI Eco-Advisor Help
==============================

Quick Start:
- Run: python launch.py
- Choose your preferred interface
- Or use: python launch.py --auto

Interfaces:
- Terminal: Text-based interface, works everywhere
- Web: Modern UI with charts, requires browser

Data Storage:
- All data saved locally in eco_advisor.db
- No internet connection required
- Your data stays private

Features:
- Track 40+ types of habits
- AI-powered personalized recommendations
- Achievement system with badges
- Export data to JSON
- Beautiful charts (web interface)

Troubleshooting:
- If web doesn't work: pip install streamlit
- If charts don't show: pip install plotly pandas
- For Windows issues: Use terminal interface
- Port 8501 in use: python kill_streamlit.py (kills all Streamlit processes)
- Want different port: python launch.py --web 8502

Direct Commands:
- Terminal: python eco_advisor.py
- Web: python eco_advisor.py --web
- Setup: python setup.py

==============================
    """
    print(help_text)
    input("Press Enter to continue...")

def main():
    """Main launcher function"""
    # Check command line arguments
    if len(sys.argv) > 1:
        if sys.argv[1] == "--auto":
            auto_launch()
            return
        elif sys.argv[1] == "--help":
            show_help()
            return
        elif sys.argv[1] == "--terminal":
            launch_terminal()
            return
        elif sys.argv[1] == "--web":
            port = int(sys.argv[2]) if len(sys.argv) > 2 else 8501
            launch_web(port)
            return

    # Check if basic dependencies are met
    missing = check_dependencies()
    critical_missing = [m for m in missing if not m.startswith(('rich', 'pandas', 'plotly', 'streamlit'))]

    if critical_missing:
        print("Critical dependencies missing:")
        for dep in critical_missing:
            print(f"   - {dep}")
        print("\nRun: python setup.py")
        sys.exit(1)

    # Show menu
    show_menu()

if __name__ == "__main__":
    main()
