"""
Application Launcher
Runs the Skill Trend Predictor application
"""

import subprocess
import sys
from pathlib import Path

def check_requirements():
    """Check if required packages are installed"""
    try:
        import streamlit
        import pandas
        import sklearn
        import plotly
        print("✓ All required packages installed")
        return True
    except ImportError as e:
        print(f"❌ Missing package: {e.name}")
        print("\nPlease install requirements:")
        print("pip install -r requirements.txt")
        return False

def main():
    """Launch the Streamlit application"""
    print("=" * 50)
    print("  Skill Trend Predictor")
    print("=" * 50)
    print()
    
    # Check if requirements are installed
    if not check_requirements():
        sys.exit(1)
    
    # Get the path to the Streamlit app
    app_path = Path(__file__).parent / 'ui' / 'app.py'
    
    if not app_path.exists():
        print(f"❌ App file not found: {app_path}")
        sys.exit(1)
    
    print("\n🚀 Launching application...")
    print("📊 Opening in browser...")
    print("\n💡 Press Ctrl+C to stop the server\n")
    
    # Run Streamlit
    subprocess.run([
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(app_path),
        "--server.headless=true"
    ])

if __name__ == "__main__":
    main()
