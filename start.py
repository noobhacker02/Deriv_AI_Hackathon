#!/usr/bin/env python3
"""
Quick Start Script for DFSA Compliance Checker
Helps you get the web app running locally in seconds
"""

import os
import sys
import subprocess
from pathlib import Path
from dotenv import load_dotenv  # Import dotenv

# Load environment variables
load_dotenv()

def print_banner():
    print("\n" + "="*70)
    print("  🛡️  DFSA COMPLIANCE CHECKER - QUICK START")
    print("="*70 + "\n")

def check_dependencies():
    """Check if required packages are installed"""
    print("Checking dependencies...")
    
    try:
        import flask
        import flask_cors
        import pdfplumber
        import google.generativeai
        import dotenv
        print("✓ All dependencies installed")
        return True
    except ImportError as e:
        print(f"✗ Missing dependency: {e}")
        print("\nInstalling dependencies...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements_web.txt"])
        return True

def check_env():
    """Check environment configuration"""
    print("\nChecking environment configuration...")
    
    # Check for GEMINI keys instead of OpenAI
    gemini_key = os.getenv('GEMINI_API_KEY_1')
    mistral_key = os.getenv('MISTRAL_API_KEY')
    use_mock = os.getenv('USE_MOCK', 'false').lower() == 'true'
    
    if not gemini_key and not use_mock:
        print("⚠️  No GEMINI_API_KEY_1 found")
        print("   (Ensure your .env file is set up correctly)")
        print("\nProceeding with MOCK mode for now...")
        os.environ['USE_MOCK'] = 'true'
    elif use_mock:
        print("✓ Using MOCK mode (no API calls)")
    else:
        print("✓ Using REAL LLM mode (Gemini + Mistral)")
        if not mistral_key:
             print("⚠️  Warning: MISTRAL_API_KEY missing (Ad checks might fail)")

def create_directories():
    """Create necessary directories"""
    print("\nCreating directories...")
    Path('uploads').mkdir(exist_ok=True)
    Path('rules_db').mkdir(exist_ok=True)
    print("✓ Directories ready")

def start_server():
    """Start the Flask server"""
    print("\n" + "="*70)
    print("  🚀 STARTING SERVER")
    print("="*70 + "\n")
    
    port = int(os.getenv('PORT', 5000))
    
    print(f"Server will start on: http://localhost:{port}")
    print(f"Open this URL in your browser: http://localhost:{port}/frontend.html")
    print("\nPress Ctrl+C to stop the server\n")
    print("="*70 + "\n")
    
    # Start the server
    os.environ['FLASK_APP'] = 'api_server.py'
    subprocess.run([sys.executable, 'api_server.py'])

def main():
    print_banner()
    
    # Run checks
    if not check_dependencies():
        print("\n❌ Failed to install dependencies")
        sys.exit(1)
    
    check_env()
    create_directories()
    
    # Start server
    try:
        start_server()
    except KeyboardInterrupt:
        print("\n\n" + "="*70)
        print("  Server stopped. Thanks for using DFSA Compliance Checker!")
        print("="*70 + "\n")
        sys.exit(0)

if __name__ == "__main__":
    main()