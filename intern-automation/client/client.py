import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from typing import Dict, List, Optional
import json


class AutomationClient:
    """
    MCP Client for Intern Management Automation.
    Connects to Report/Certificate server and Review server.
    """
    
    def __init__(self, servers_config: Dict):
        """
        Initialize automation client with server configurations.
        
        Args:
            servers_config: Dictionary with server configurations
        """
        self.servers_config = servers_config
        self.client = None
        self.tools = {}
    
    async def initialize(self):
        """Connect to all MCP servers and load available tools."""
        try:
            self.client = MultiServerMCPClient(self.servers_config)
            tools = await self.client.get_tools()
            self.tools = {tool.name: tool for tool in tools}
            print(f"✅ Connected to MCP servers. Available tools: {list(self.tools.keys())}")
        except Exception as e:
            print(f"❌ Failed to initialize MCP client: {e}")
            raise
    
    def _parse_result(self, result):
        """Parse MCP result - handle both dict and JSON string."""
        if isinstance(result, str):
            try:
                return json.loads(result)
            except json.JSONDecodeError:
                return {'status': 'error', 'error_message': 'Failed to parse response'}
        return result
    
    async def generate_task_report(
        self,
        task_id: str,
        title: str,
        description: str,
        resources: List[str],
        attachments_metadata: List[Dict[str, str]],
        output_required: str,
        deadline: str,
        assigned_to: List[str],
        assigned_by: str,
        assigned_date: str
    ) -> Dict:
        """
        Generate HTML task report.
        
        Returns:
            Dict with report_html and status
        """
        if not self.client:
            await self.initialize()
        
        tool = self.tools.get("generate_task_report")
        if not tool:
            raise ValueError("generate_task_report tool not found")
        
        task_data = {
            "task_id": task_id,
            "title": title,
            "description": description,
            "resources": resources,
            "attachments_metadata": attachments_metadata,
            "output_required": output_required,
            "deadline": deadline,
            "assigned_to": assigned_to,
            "assigned_by": assigned_by,
            "assigned_date": assigned_date
        }
        
        result = await tool.ainvoke(task_data)
        return self._parse_result(result)
    
    async def generate_certificate(
        self,
        intern_title: str,
        intern_name: str,
        internship_id: str,
        organization_name: str,
        start_date: str,
        end_date: str,
        project_domain: str,
        overall_score: float,
        threshold: float,
        company_name: str,
        company_tagline: str = "",
        reference_number: str = "",
        signatory_name: str = "",
        signatory_designation: str = "",
        company_address: str = "",
        company_registration: str = ""
    ) -> Dict:
        """
        Generate HTML certificate with conditional badge.
        
        Returns:
            Dict with certificate_html, has_badge, appreciation_text, status
        """
        if not self.client:
            await self.initialize()
        
        tool = self.tools.get("generate_certificate")
        if not tool:
            raise ValueError("generate_certificate tool not found")
        
        cert_data = {
            "intern_title": intern_title,
            "intern_name": intern_name,
            "internship_id": internship_id,
            "organization_name": organization_name,
            "start_date": start_date,
            "end_date": end_date,
            "project_domain": project_domain,
            "overall_score": overall_score,
            "threshold": threshold,
            "company_name": company_name,
            "company_tagline": company_tagline,
            "reference_number": reference_number,
            "signatory_name": signatory_name,
            "signatory_designation": signatory_designation,
            "company_address": company_address,
            "company_registration": company_registration
        }
        
        result = await tool.ainvoke(cert_data)
        return self._parse_result(result)
    
    async def review_task_submission(
        self,
        task_id: str,
        zip_file_path: str,
        task_requirements: Dict,
        scoring_rubric: Dict
    ) -> Dict:
        """
        Review task submission and return score + feedback.
        
        Args:
            task_id: Unique task identifier
            zip_file_path: Path to submitted ZIP file
            task_requirements: Requirements dict
            scoring_rubric: Scoring rubric dict
        
        Returns:
            Dict with score, feedback, breakdown, pass status
        """
        if not self.client:
            await self.initialize()
        
        tool = self.tools.get("review_task_submission")
        if not tool:
            raise ValueError("review_task_submission tool not found")
        
        review_data = {
            "task_id": task_id,
            "zip_file_path": zip_file_path,
            "task_requirements": task_requirements,
            "scoring_rubric": scoring_rubric
        }
        
        result = await tool.ainvoke(review_data)
        return self._parse_result(result)


# Global client instance
automation_client = None


async def get_automation_client(servers_config: Dict) -> AutomationClient:
    """Get or create global automation client instance."""
    global automation_client
    if automation_client is None:
        automation_client = AutomationClient(servers_config)
        await automation_client.initialize()
    return automation_client


# Convenience functions for main backend

async def generate_task_report_html(task_data: Dict, servers_config: Dict) -> Dict:
    """
    Generate task report HTML.
    
    Args:
        task_data: Dictionary with task information
        servers_config: Server configuration
    
    Returns:
        Dictionary with report_html and status
    """
    try:
        client = await get_automation_client(servers_config)
        result = await client.generate_task_report(**task_data)
        return result
    except Exception as e:
        return {
            'report_html': '',
            'status': 'error',
            'error_message': str(e)
        }


async def generate_certificate_html(cert_data: Dict, servers_config: Dict) -> Dict:
    """
    Generate certificate HTML.
    
    Args:
        cert_data: Dictionary with certificate information
        servers_config: Server configuration
    
    Returns:
        Dictionary with certificate_html, has_badge, appreciation_text
    """
    try:
        client = await get_automation_client(servers_config)
        result = await client.generate_certificate(**cert_data)
        return result
    except Exception as e:
        return {
            'certificate_html': '',
            'has_badge': False,
            'appreciation_text': '',
            'status': 'error',
            'error_message': str(e)
        }


async def review_submission(review_data: Dict, servers_config: Dict) -> Dict:
    """
    Review task submission.
    
    Args:
        review_data: Dictionary with submission info, requirements, rubric
        servers_config: Server configuration
    
    Returns:
        Dictionary with score, feedback, breakdown
    """
    try:
        client = await get_automation_client(servers_config)
        result = await client.review_task_submission(**review_data)
        return result
    except Exception as e:
        return {
            'task_id': review_data.get('task_id', 'unknown'),
            'total_score': 0.0,
            'max_score': 100.0,
            'breakdown': {},
            'feedback': [f'Error: {str(e)}'],
            'pass': False,
            'status': 'error',
            'error_message': str(e)
        }
