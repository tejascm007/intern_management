# Intern Automation Project
# Intern Management Automation Backend

MCP-based automation system for intern management with task report generation, certificate creation, and submission review.

## Architecture

Main Backend (Node.js/Express)
↓
MCP Client (Python)
↓
┌─────────────────────────────────────────┐
│ MCP Servers (Python + FastMCP)          │
│ ├─ Report & Certificate Server          │
│ │ ├─ Task Report Generation (HTML)      │
│ │ └─ Certificate Generation (HTML)      │
│ └─ Review Server                        │
│ └─ Submission Review & Scoring          │
└─────────────────────────────────────────┘