#!/usr/bin/env python3
"""
RAG Chatbot Startup Script
==========================

This script helps you start the RAG chatbot backend and frontend.

Usage:
    python start_app.py [option]

Options:
    backend    - Start only the backend server
    frontend   - Start only the frontend UI
    both       - Start both backend and frontend (default)
    test       - Run a quick test of the system
"""

import sys
import subprocess
import time
import threading
import requests
from pathlib import Path

def print_banner():
    """Print the application banner"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                    Private RAG Chatbot                      ║
║                                                              ║
║  🤖 Local Document RAG + Web Search                        ║
║  🔒 Privacy-focused AI Assistant                            ║
║  🚀 Powered by TinyLlama                                    ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import torch
        import transformers
        import langchain
        import PyQt6
        import flask
        import requests
        print("✅ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def start_backend():
    """Start the backend server"""
    print("🚀 Starting backend server...")
    print("📡 API will be available at: http://localhost:5000")
    print("⏳ Initializing RAG components (this may take a moment)...")
    
    try:
        subprocess.run([sys.executable, "run_backend.py"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Backend stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Backend error: {e}")

def start_frontend():
    """Start the frontend UI"""
    print("🎨 Starting frontend UI...")
    print("🖥️  GUI will open in a new window")
    
    try:
        subprocess.run([sys.executable, "run_frontend.py"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Frontend stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Frontend error: {e}")

def start_both():
    """Start both backend and frontend"""
    print("🔄 Starting both backend and frontend...")
    
    # Start backend in a separate thread
    backend_thread = threading.Thread(target=start_backend, daemon=True)
    backend_thread.start()
    
    # Wait a bit for backend to initialize
    print("⏳ Waiting for backend to initialize...")
    time.sleep(10)
    
    # Start frontend
    start_frontend()

def test_system():
    """Test the system with a sample question"""
    print("🧪 Testing the RAG system...")
    
    try:
        # Test backend health
        response = requests.get("http://localhost:5000/health", timeout=10)
        if response.status_code == 200:
            print("✅ Backend is healthy")
            
            # Test with a sample question
            test_response = requests.get("http://localhost:5000/test", timeout=30)
            if test_response.status_code == 200:
                data = test_response.json()
                print(f"✅ Test successful!")
                print(f"Question: {data.get('question')}")
                print(f"Answer: {data.get('answer')[:100]}...")
                print(f"Sources: {data.get('sources')}")
            else:
                print("❌ Test failed")
        else:
            print("❌ Backend is not healthy")
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to backend. Please start the backend first.")
    except Exception as e:
        print(f"❌ Test error: {e}")

def main():
    """Main function"""
    print_banner()
    
    if not check_dependencies():
        return
    
    # Parse command line arguments
    option = sys.argv[1] if len(sys.argv) > 1 else "both"
    
    if option == "backend":
        start_backend()
    elif option == "frontend":
        start_frontend()
    elif option == "both":
        start_both()
    elif option == "test":
        test_system()
    else:
        print("Invalid option. Use: backend, frontend, both, or test")
        print(__doc__)

if __name__ == "__main__":
    main()
