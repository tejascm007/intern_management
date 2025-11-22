from supabase import create_client, Client
from typing import Optional
import os
from datetime import datetime


class SupabaseService:
    """
    Service for interacting with Supabase Storage.
    """
    
    def __init__(self, config):
        """Initialize Supabase client."""
        self.supabase: Client = create_client(
            config['url'],
            config['key']
        )
        self.bucket_name = config['bucket_name']
    
    def upload_pdf(
        self,
        pdf_content: bytes,
        filename: str,
        folder: str = 'reports'
    ) -> dict:
        """
        Upload PDF to Supabase Storage.
        
        Args:
            pdf_content: PDF file content as bytes
            filename: Name for the file
            folder: Folder in bucket (reports/certificates)
        
        Returns:
            Dict with public URL and status
        """
        try:
            path = f"{folder}/{filename}"
            
            # Upload file
            result = self.supabase.storage.from_(self.bucket_name).upload(
                path=path,
                file=pdf_content,
                file_options={"content-type": "application/pdf"}
            )
            
            # Get public URL
            public_url = self.supabase.storage.from_(self.bucket_name).get_public_url(path)
            
            return {
                'status': 'success',
                'public_url': public_url,
                'path': path
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }
    
    def download_file(self, file_path: str) -> Optional[bytes]:
        """
        Download file from Supabase Storage.
        
        Args:
            file_path: Path to file in bucket (e.g., 'resources/file.pdf')
        
        Returns:
            File content as bytes or None if error
        """
        try:
            result = self.supabase.storage.from_(self.bucket_name).download(file_path)
            return result
        except Exception as e:
            print(f"Error downloading file: {e}")
            return None
    
    def get_public_url(self, file_path: str) -> str:
        """
        Get public URL for a file.
        
        Args:
            file_path: Path to file in bucket
        
        Returns:
            Public URL string
        """
        return self.supabase.storage.from_(self.bucket_name).get_public_url(file_path)


# Global service instance
supabase_service = None


def get_supabase_service(config):
    """Get or create global Supabase service instance."""
    global supabase_service
    if supabase_service is None:
        supabase_service = SupabaseService(config)
    return supabase_service
