#!/usr/bin/env python3
"""
Startup script for Quantum Fraud Detection System
"""

import os
import sys
import subprocess
import time
import webbrowser
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed"""
    print("🔍 Checking dependencies...")
    
    required_packages = [
        'flask', 'flask-cors', 'pandas', 'numpy', 'scikit-learn',
        'networkx', 'matplotlib', 'plotly'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing packages: {', '.join(missing_packages)}")
        print("Please install them using: pip install -r requirements.txt")
        return False
    
    print("✅ All dependencies are installed")
    return True

def create_directories():
    """Create necessary directories"""
    print("📁 Creating directories...")
    
    directories = [
        "uploads",
        "static/graphs", 
        "static/quantum_viz"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    print("✅ Directories created")

def start_backend():
    """Start the Flask backend server"""
    print("🚀 Starting backend server...")
    
    try:
        # Start the Flask app
        from app import create_app
        app = create_app()
        
        print("✅ Backend server started successfully!")
        print("🌐 Server running at: http://localhost:5000")
        print("📱 3D Interface available at: http://localhost:5000/ui")
        print("🔧 API base URL: http://localhost:5000/api")
        
        # Open the UI in browser after a short delay
        def open_browser():
            time.sleep(2)
            try:
                webbrowser.open("http://localhost:5000/ui")
                print("🌐 Opened 3D interface in your browser")
            except:
                print("⚠️ Could not open browser automatically")
                print("   Please manually open: http://localhost:5000/ui")
        
        import threading
        browser_thread = threading.Thread(target=open_browser)
        browser_thread.daemon = True
        browser_thread.start()
        
        # Run the Flask app
        app.run(host="0.0.0.0", port=5000, debug=True)
        
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Failed to start server: {e}")
        return False
    
    return True

def main():
    """Main startup function"""
    print("⚛️ Quantum Fraud Detection System")
    print("=" * 40)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    print("\n🎯 Starting the system...")
    print("Press Ctrl+C to stop the server")
    print("-" * 40)
    
    # Start backend
    start_backend()

if __name__ == "__main__":
    main()

