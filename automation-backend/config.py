import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Project paths
BASE_DIR = Path(__file__).parent  # automation-backend/
PROJECT_ROOT = BASE_DIR.parent     # intern/
MCP_CLIENT_DIR = PROJECT_ROOT / "intern-automation" / "client"
REPORT_CERT_SERVER = PROJECT_ROOT / "intern-automation" / "servers" / "report-certificate-server" / "main.py"
REVIEW_SERVER = PROJECT_ROOT / "intern-automation" / "servers" / "review-server" / "main.py"

# Flask configuration
FLASK_CONFIG = {
    'DEBUG': os.getenv('FLASK_DEBUG', 'True').lower() == 'true',
    'HOST': os.getenv('FLASK_HOST', '0.0.0.0'),
    'PORT': int(os.getenv('FLASK_PORT', 5000))
}

# Email configuration
EMAIL_CONFIG = {
    'smtp_server': os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
    'smtp_port': int(os.getenv('SMTP_PORT', 587)),
    'sender_email': os.getenv('SENDER_EMAIL'),
    'sender_password': os.getenv('EMAIL_PASSWORD'),
    'use_tls': True
}

# Supabase Configuration
SUPABASE_CONFIG = {
    'url': os.getenv('SUPABASE_URL'),
    'key': os.getenv('SUPABASE_KEY'),
    'bucket_name': 'intern-documents'  # Your Supabase bucket name
}

# PDF Configuration
PDF_CONFIG = {
    'options': {
        
    }
}


# MCP Server configuration
# Use absolute path to python in your virtual environment
VENV_PYTHON = str(PROJECT_ROOT / ".venv" / "Scripts" / "python.exe")  # Windows
# For Linux/Mac: VENV_PYTHON = str(PROJECT_ROOT / ".venv" / "bin" / "python")

MCP_SERVERS_CONFIG = {
    "report-certificate": {
        "transport": "stdio",
        "command": VENV_PYTHON,  # Use venv python
        "args": [str(REPORT_CERT_SERVER)]
    },
    "review": {
        "transport": "stdio",
        "command": VENV_PYTHON,  # Use venv python
        "args": [str(REVIEW_SERVER)]
    }
}

# File upload configuration
UPLOAD_FOLDER = BASE_DIR / "uploads"
UPLOAD_FOLDER.mkdir(exist_ok=True)
MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB max file size

# Verify paths exist
print(f"📂 Config Verification:")
print(f"  BASE_DIR: {BASE_DIR}")
print(f"  PROJECT_ROOT: {PROJECT_ROOT}")
print(f"  MCP_CLIENT_DIR: {MCP_CLIENT_DIR} (exists: {MCP_CLIENT_DIR.exists()})")
print(f"  REPORT_CERT_SERVER: {REPORT_CERT_SERVER} (exists: {REPORT_CERT_SERVER.exists()})")
print(f"  REVIEW_SERVER: {REVIEW_SERVER} (exists: {REVIEW_SERVER.exists()})")
print(f"  VENV_PYTHON: {VENV_PYTHON} (exists: {Path(VENV_PYTHON).exists()})")
