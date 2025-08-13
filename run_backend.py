#!/usr/bin/env python3
"""
RAG Chatbot Backend Runner
=======================

This script runs the backend server for the RAG chatbot.
"""

import sys
import os
import subprocess

def main():
    # Ensure we're in the correct directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # Run the backend server
    print("🚀 Starting RAG Chatbot Backend...")
    try:
        # Run the backend server directly
        subprocess.run([sys.executable, "backend_server.py"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Backend stopped by user")
    except Exception as e:
        print(f"❌ Backend error: {e}")

if __name__ == "__main__":
    main()