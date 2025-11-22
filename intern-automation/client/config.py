# Client Config
import os
from pathlib import Path

# Get project root directory
PROJECT_ROOT = Path(__file__).parent.parent

# Server paths
REPORT_CERT_SERVER_PATH = PROJECT_ROOT / "servers" / "report-certificate-server" / "main.py"
REVIEW_SERVER_PATH = PROJECT_ROOT / "servers" / "review-server" / "main.py"

# Python executable (update if using virtual environment)
PYTHON_EXECUTABLE = "python"  # or "python3" or "/path/to/venv/bin/python"

# MCP Server Configuration
SERVERS_CONFIG = {
    "report-certificate": {
        "transport": "stdio",
        "command": PYTHON_EXECUTABLE,
        "args": [str(REPORT_CERT_SERVER_PATH)]
    },
    "review": {
        "transport": "stdio",
        "command": PYTHON_EXECUTABLE,
        "args": [str(REVIEW_SERVER_PATH)]
    }
}

# Alternative: If you deploy servers as HTTP endpoints
# SERVERS_CONFIG = {
#     "report-certificate": {
#         "transport": "streamable_http",
#         "url": "http://localhost:5001/mcp"
#     },
#     "review": {
#         "transport": "streamable_http",
#         "url": "http://localhost:5002/mcp"
#     }
# }
