import subprocess
import sys
import os


def main():
    print("=" * 50)
    print("  🏥 Medical AI Agent with LangGraph")
    print("=" * 50)
    
    app_path = os.path.join(os.path.dirname(__file__), "app.py")
    
    print("\n🚀 Starting Streamlit app...")
    print("📍 http://localhost:8501")
    print("=" * 50)
    
    subprocess.run([
        sys.executable, "-m", "streamlit", "run", app_path,
        "--server.port", "8501",
        "--server.address", "localhost"
    ])


if __name__ == "__main__":
    main()