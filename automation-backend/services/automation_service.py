import sys
from pathlib import Path
import asyncio

# Add client directory to path - corrected path
BASE_DIR = Path(__file__).parent.parent  # automation-backend/
PROJECT_ROOT = BASE_DIR.parent           # intern/
CLIENT_DIR = PROJECT_ROOT / "intern-automation" / "client"

sys.path.insert(0, str(CLIENT_DIR))

# Now import from client
from client import generate_task_report_html, generate_certificate_html, review_submission


class AutomationService:
    """
    Service wrapper for MCP automation client.
    Provides synchronous interface for Flask routes.
    """
    
    def __init__(self, servers_config):
        """
        Initialize automation service with MCP server configuration.
        
        Args:
            servers_config: MCP servers configuration dict
        """
        self.servers_config = servers_config
    
    def generate_task_report(self, task_data: dict) -> dict:
        """
        Generate HTML task report.
        
        Args:
            task_data: Dictionary with task information
        
        Returns:
            Dict with report_html and status
        """
        return asyncio.run(
            generate_task_report_html(task_data, self.servers_config)
        )
    
    def generate_certificate(self, cert_data: dict) -> dict:
        """
        Generate HTML certificate with conditional badge.
        
        Args:
            cert_data: Dictionary with certificate information
        
        Returns:
            Dict with certificate_html, has_badge, appreciation_text
        """
        return asyncio.run(
            generate_certificate_html(cert_data, self.servers_config)
        )
    
    def review_submission(self, review_data: dict) -> dict:
        """
        Review task submission.
        
        Args:
            review_data: Dictionary with submission info, requirements, rubric
        
        Returns:
            Dict with score, feedback, breakdown
        """
        return asyncio.run(
            review_submission(review_data, self.servers_config)
        )


# Global automation service instance
automation_service = None


def get_automation_service(servers_config):
    """Get or create global automation service instance."""
    global automation_service
    if automation_service is None:
        automation_service = AutomationService(servers_config)
    return automation_service
