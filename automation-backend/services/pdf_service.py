from xhtml2pdf import pisa
from io import BytesIO
from typing import Optional


class PDFService:
    """
    Service for converting HTML to PDF using xhtml2pdf.
    Pure Python - works on Windows without system dependencies.
    """
    
    def __init__(self, config):
        """Initialize PDF service."""
        self.config = config
    
    def html_to_pdf(self, html_content: str) -> Optional[bytes]:
        """
        Convert HTML string to PDF bytes.
        
        Args:
            html_content: HTML content as string
        
        Returns:
            PDF content as bytes or None if error
        """
        try:
            # Create a BytesIO buffer to receive PDF data
            pdf_buffer = BytesIO()
            
            # Convert HTML to PDF
            pisa_status = pisa.CreatePDF(
                html_content,
                dest=pdf_buffer
            )
            
            # Check for errors
            if pisa_status.err:
                print(f"Error converting HTML to PDF: {pisa_status.err}")
                return None
            
            # Get PDF bytes
            pdf_bytes = pdf_buffer.getvalue()
            pdf_buffer.close()
            
            return pdf_bytes
            
        except Exception as e:
            print(f"Error converting HTML to PDF: {e}")
            return None
    
    def html_file_to_pdf(self, html_file_path: str) -> Optional[bytes]:
        """
        Convert HTML file to PDF bytes.
        
        Args:
            html_file_path: Path to HTML file
        
        Returns:
            PDF content as bytes or None if error
        """
        try:
            # Read HTML file
            with open(html_file_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            # Convert using html_to_pdf method
            return self.html_to_pdf(html_content)
            
        except Exception as e:
            print(f"Error converting HTML file to PDF: {e}")
            return None


# Global service instance
pdf_service = None


def get_pdf_service(config):
    """Get or create global PDF service instance."""
    global pdf_service
    if pdf_service is None:
        pdf_service = PDFService(config)
    return pdf_service
