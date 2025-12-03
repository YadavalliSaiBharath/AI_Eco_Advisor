#!/usr/bin/env python3
"""
AI Eco-Advisor Launcher
Easy way to run the terminal or web version
"""

import argparse
import subprocess
import sys
import os
from pathlib import Path

def check_requirements():
    """Check if required files exist"""
    required_files = ["eco_advisor.py", "web_dashboard.py"]
    missing_files = []

    for file in required_files:
        if not Path(file).exists():
            missing_files.append(file)

    if missing_files:
        print("❌ Missing required files:")
        for file in missing_files:
            print(f"   - {file}")
        print("\nPlease ensure all files are in the current directory.")
        return False

    return True

def run_terminal():
    """Run the terminal version"""
    print("🌱 Starting AI Eco-Advisor (Terminal Version)")
    print("Type '7' or 'quit' to exit")
    print("-" * 50)

    try:
        subprocess.run([sys.executable, "eco_advisor.py"])
    except KeyboardInterrupt:
        print("\n👋 Thanks for using AI Eco-Advisor!")
    except Exception as e:
        print(f"❌ Error running terminal version: {e}")

def run_web(port=8501):
    """Run the web dashboard"""
    print("🌐 Starting AI Eco-Advisor (Web Dashboard)")
    print(f"🌍 Opening web browser to http://localhost:{port}")
    print("Press Ctrl+C to stop the server")
    print("-" * 50)

    try:
        # Check if streamlit is available
        import streamlit
        cmd = [sys.executable, "-m", "streamlit", "run", "web_dashboard.py", "--server.port", str(port)]
        subprocess.run(cmd, shell=True)  # Added shell=True for Windows compatibility
    except ImportError:
        print("❌ Streamlit is not installed.")
        print("Install it with: pip install streamlit")
        print("Or run the terminal version instead: python run.py terminal")
    except KeyboardInterrupt:
        print("\n👋 Web server stopped")
    except Exception as e:
        print(f"❌ Error running web version: {e}")

def show_info():
    """Show information about the project"""
    info = """
🌱 AI Eco-Advisor: Your Personal Sustainability Companion

📋 Description:
   An intelligent, AI-powered carbon footprint tracker that learns your
   habits and provides personalized sustainability recommendations.

✨ Features:
   • 🤖 AI-powered personalized analysis
   • 📊 40+ habit types (transport, food, energy, digital)
   • 🏆 Achievement system with 6 badges
   • 💾 Local SQLite database (private & secure)
   • 🌐 Beautiful web dashboard with charts
   • 📱 Terminal interface for quick tracking

🚀 Usage:
   python run.py terminal    # Terminal interface
   python run.py web        # Web dashboard
   python run.py info       # Show this info

📚 Help:
   Run the app and select option 6 for detailed help

🔗 Links:
   • README.md for full documentation
   • Web dashboard requires: pip install streamlit plotly

    """
    print(info)

def main():
    parser = argparse.ArgumentParser(description="AI Eco-Advisor Launcher")
    parser.add_argument("mode", nargs="?", default="terminal",
                       choices=["terminal", "web", "info"],
                       help="Run mode: terminal (default), web, or info")
    parser.add_argument("--port", type=int, default=8501,
                       help="Port for web dashboard (default: 8501)")

    args = parser.parse_args()

    if not check_requirements():
        sys.exit(1)

    if args.mode == "info":
        show_info()
    elif args.mode == "web":
        run_web(args.port)
    else:  # terminal
        run_terminal()

if __name__ == "__main__":
    main()
