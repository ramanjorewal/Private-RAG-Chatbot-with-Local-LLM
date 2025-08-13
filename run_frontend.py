#!/usr/bin/env python3
"""
RAG Chatbot Frontend Runner
========================

This script runs the frontend UI for the RAG chatbot.
"""

import sys
import os
import subprocess

def main():
    # Ensure we're in the correct directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # Run the frontend UI
    print("🎨 Starting RAG Chatbot Frontend...")
    try:
        # Run the UI directly
        subprocess.run([sys.executable, "ui.py"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Frontend stopped by user")
    except Exception as e:
        print(f"❌ Frontend error: {e}")

if __name__ == "__main__":
    main()