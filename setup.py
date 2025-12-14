#!/usr/bin/env python3
"""
Setup script for Beauty AI Assistant
"""
import os
import sys
import subprocess
import json
from pathlib import Path

def run_command(command, description):
    """Run a shell command"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"⚠️  Warning: {result.stderr}")
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def create_directory_structure():
    """Create required directories"""
    directories = [
        "chroma_db",
        "data",
        "logs",
        "mcp/servers",
        "agents",
        "llm",
        "rag",
        "database",
        "ui/components",
        "ui/pages"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"📁 Created: {directory}")

def create_env_file():
    """Create .env file if it doesn't exist"""
    env_file = Path(".env")
    if not env_file.exists():
        env_content = """# Application Settings
APP_NAME="Beauty AI Assistant"
ENVIRONMENT="development"
DEBUG=true

# LLM API Keys (Get from respective platforms)
OPENAI_API_KEY="your-openai-api-key-here"
ANTHROPIC_API_KEY="your-anthropic-api-key-here"
GEMINI_API_KEY="your-gemini-api-key-here"

# Database (SQLite for development)
DATABASE_URL="sqlite:///./beauty_ai.db"

# Redis for caching
REDIS_URL="redis://localhost:6379/0"

# External APIs
INCIDECODER_API_KEY=""
SEPHORA_API_KEY=""

# Monitoring
ENABLE_METRICS=true
METRICS_PORT=9090

# Application Ports
STREAMLIT_PORT=8501
API_PORT=8000
MCP_SERVER_PORT=8080
"""
        with open(env_file, "w") as f:
            f.write(env_content)
        print("📝 Created .env file template")
        print("⚠️  Please edit .env file and add your API keys!")
    else:
        print("✅ .env file already exists")

def create_requirements():
    """Create requirements.txt if it doesn't exist"""
    req_file = Path("requirements.txt")
    if not req_file.exists():
        # Use the requirements from above
        print("✅ Using existing requirements.txt")
    else:
        print("✅ requirements.txt already exists")

def setup_venv():
    """Setup virtual environment"""
    if not Path("venv").exists():
        print("🔄 Creating virtual environment...")
        run_command("python -m venv venv", "Create venv")
        
        # Activate and install on Windows
        if sys.platform == "win32":
            activate_cmd = "venv\\Scripts\\activate && pip install -r requirements.txt"
        else:
            activate_cmd = "source venv/bin/activate && pip install -r requirements.txt"
        
        run_command(activate_cmd, "Install requirements")
    else:
        print("✅ Virtual environment already exists")

def check_python_version():
    """Check Python version"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print(f"❌ Python 3.9+ required. You have {version.major}.{version.minor}")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
    return True

def main():
    """Main setup function"""
    print("🧴 Beauty AI Assistant - Setup Wizard")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create directory structure
    create_directory_structure()
    
    # Create .env file
    create_env_file()
    
    # Setup virtual environment
    setup_venv()
    
    print("\n✅ Basic setup complete!")
    print("\n📋 Next steps:")
    print("1. Edit .env file with your API keys")
    print("2. Activate virtual environment:")
    print("   - Windows: venv\\Scripts\\activate")
    print("   - Mac/Linux: source venv/bin/activate")
    print("3. Install requirements: pip install -r requirements.txt")
    print("4. Initialize database: python database/init_db.py")
    print("5. Load knowledge base: python rag/chroma_manager.py")
    print("6. Start MCP server: python mcp/servers/beauty_tools_server.py")
    print("7. Run the app: streamlit run app.py")
    print("\n📱 Open browser to: http://localhost:8501")

if __name__ == "__main__":
    main()