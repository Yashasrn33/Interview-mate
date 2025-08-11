#!/usr/bin/env python3
"""
Startup script for InterviewMate
This script helps ensure proper environment setup before launching Streamlit
"""
import sys
import os
import subprocess
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed"""
    missing = []
    
    try:
        import streamlit
    except ImportError:
        missing.append("streamlit")
    
    try:
        import openai
    except ImportError:
        missing.append("openai")
    
    try:
        import sentence_transformers
    except ImportError:
        missing.append("sentence-transformers")
    
    try:
        import faiss
    except ImportError:
        missing.append("faiss-cpu")
    
    try:
        from bs4 import BeautifulSoup
    except ImportError:
        missing.append("beautifulsoup4")
    
    try:
        import pydantic
    except ImportError:
        missing.append("pydantic")
    
    if missing:
        print("❌ Missing dependencies:")
        for dep in missing:
            print(f"   - {dep}")
        print("\nPlease install them with:")
        print(f"   pip install {' '.join(missing)}")
        return False
    
    print("✅ All dependencies are installed!")
    return True

def check_api_key():
    """Check if API key is configured"""
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("⚠️  No OpenAI API key found in environment variables")
        print("   You can:")
        print("   1. Set it: export OPENAI_API_KEY='your-key-here'")
        print("   2. Enter it in the Streamlit UI sidebar")
        print("   3. Create a .env file with OPENAI_API_KEY=your-key")
        return False
    
    print("✅ OpenAI API key found!")
    return True

def main():
    """Main startup function"""
    print("🎯 Starting InterviewMate...")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        return 1
    
    # Check API key (optional warning)
    check_api_key()
    
    # Set up paths
    current_dir = Path(__file__).parent
    os.chdir(current_dir)
    
    print("\n🚀 Launching Streamlit app...")
    print("   Opening in your default browser...")
    print("   Press Ctrl+C to stop the server")
    print("=" * 50)
    
    # Launch Streamlit
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"], check=True)
    except KeyboardInterrupt:
        print("\n👋 InterviewMate stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Failed to start Streamlit: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
