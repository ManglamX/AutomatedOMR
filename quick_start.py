"""
Quick start script for the OMR Evaluation System.
This script will start both the API and dashboard.
"""

import os
import sys
import subprocess
import time
import threading
import signal
import webbrowser
from pathlib import Path

def start_api():
    """Start the API server."""
    print("🚀 Starting OMR API server...")
    try:
        subprocess.run([sys.executable, "run_api.py"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 API server stopped")
    except Exception as e:
        print(f"❌ API server error: {e}")

def start_dashboard():
    """Start the dashboard."""
    print("🚀 Starting OMR Dashboard...")
    try:
        subprocess.run([sys.executable, "run_dashboard.py"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Dashboard stopped")
    except Exception as e:
        print(f"❌ Dashboard error: {e}")

def check_dependencies():
    """Check if all dependencies are installed."""
    try:
        import flask
        import streamlit
        import cv2
        import numpy
        import sklearn
        print("✅ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def check_database():
    """Check if database is initialized."""
    db_path = "omr_evaluation.db"
    if os.path.exists(db_path):
        print("✅ Database exists")
        return True
    else:
        print("⚠️  Database not found, initializing...")
        try:
            subprocess.run([sys.executable, "src/utils/init_db.py"], check=True)
            print("✅ Database initialized")
            return True
        except Exception as e:
            print(f"❌ Database initialization failed: {e}")
            return False

def open_browser():
    """Open the dashboard in browser after a delay."""
    time.sleep(3)
    try:
        webbrowser.open("http://localhost:8501")
        print("🌐 Opening dashboard in browser...")
    except Exception as e:
        print(f"⚠️  Could not open browser: {e}")

def main():
    """Main function."""
    print("🎯 OMR Evaluation System - Quick Start")
    print("=" * 40)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check database
    if not check_database():
        sys.exit(1)
    
    # Start browser in background
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    # Start API server in background
    api_thread = threading.Thread(target=start_api)
    api_thread.daemon = True
    api_thread.start()
    
    # Wait a moment for API to start
    time.sleep(2)
    
    # Start dashboard (this will block)
    try:
        start_dashboard()
    except KeyboardInterrupt:
        print("\n🛑 Shutting down...")
        sys.exit(0)

if __name__ == "__main__":
    main()
