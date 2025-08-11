"""
Main entry point for InterviewMate Application
Run with: streamlit run app.py
"""
import sys
from pathlib import Path

# Add current directory to path for imports
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# Import and run the Streamlit app
from src.ui.streamlit_app import main

if __name__ == "__main__":
    main()
