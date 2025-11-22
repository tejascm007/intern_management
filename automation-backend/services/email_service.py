import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from typing import Optional, List
import mimetypes


class EmailService:
    """
    Email service for sending automated emails via SMTP.
    """
    
    def __init__(self, config):
        self.smtp_server = config['smtp_server']
        self.smtp_port = config['smtp_port']
        self.sender_email = config['sender_email']
        self.sender_password = config['sender_password']
        self.use_tls = config.get('use_tls', True)
    
    def send_task_assignment_email(
        self,
        to_email: str,
        intern_name: str,
        task_title: str,
        deadline: str,
        pdf_url: str,
        pdf_bytes: Optional[bytes] = None,
        resource_links: Optional[List[dict]] = None
    ) -> dict:
        """
        Send task assignment email with PDF attachment.
        
        Args:
            to_email: Intern's email address
            intern_name: Name of intern
            task_title: Title of the task
            deadline: Task deadline
            pdf_url: Supabase URL to download PDF
            pdf_bytes: Optional PDF content to attach
            resource_links: Optional list of {name, url} dicts
        
        Returns:
            Dict with status and message
        """
        subject = f"New Task Assigned - {task_title}"
        
        # Build resource links HTML
        resources_html = ""
        if resource_links:
            resources_html = "<h3>📚 Resource Files:</h3><ul>"
            for resource in resource_links:
                resources_html += f'<li><a href="{resource["url"]}" style="color: #3498db; text-decoration: none;">{resource["name"]}</a></li>'
            resources_html += "</ul>"
        
        html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px;">
            <div style="background-color: #f8f9fa; padding: 20px; border-radius: 8px; margin-bottom: 20px;">
                <h2 style="color: #2c3e50; margin-top: 0;">Hello {intern_name}! 👋</h2>
                <p>You have been assigned a new task: <strong>{task_title}</strong></p>
                <p>⏰ <strong>Deadline:</strong> {deadline}</p>
            </div>
            
            <div style="background-color: #fff; border: 2px solid #3498db; border-radius: 8px; padding: 20px; margin: 20px 0;">
                <h3 style="margin-top: 0; color: #2c3e50;">📄 Task Report</h3>
                <p>Please review the attached PDF for complete task details.</p>
                <p style="text-align: center; margin: 20px 0;">
                    <a href="{pdf_url}" 
                       style="background-color: #3498db; 
                              color: white; 
                              padding: 12px 30px; 
                              text-align: center; 
                              text-decoration: none; 
                              display: inline-block; 
                              border-radius: 6px;
                              font-weight: bold;">
                        📥 Download Task Report
                    </a>
                </p>
            </div>
            
            {resources_html}
            
            <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #ecf0f1;">
                <p>Please review the task details carefully and submit your work before the deadline.</p>
                <p style="color: #7f8c8d; font-size: 14px;">
                    Best regards,<br>
                    Intern Management System
                </p>
            </div>
        </body>
        </html>
        """
        
        # Attach PDF if provided
        attachments = []
        if pdf_bytes:
            attachments.append({
                'content': pdf_bytes,
                'filename': f'{task_title.replace(" ", "_")}_Report.pdf',
                'mime_type': 'application/pdf'
            })
        
        return self._send_html_email(to_email, subject, html_body, attachments)
    
    def send_review_complete_email(
        self,
        to_email: str,
        intern_name: str,
        task_title: str,
        score: float,
        max_score: float,
        passed: bool,
        feedback: List[str]
    ) -> dict:
        """
        Send task review results email to intern (text only, no attachments).
        """
        subject = f"Task Review Complete - {task_title}"
        
        status_color = "#27ae60" if passed else "#e74c3c"
        status_text = "PASSED ✅" if passed else "NEEDS IMPROVEMENT ❌"
        
        feedback_html = "".join([f"<li style='margin: 8px 0;'>{fb}</li>" for fb in feedback])
        
        html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px;">
            <div style="background-color: #f8f9fa; padding: 20px; border-radius: 8px; margin-bottom: 20px;">
                <h2 style="color: #2c3e50; margin-top: 0;">Hello {intern_name}!</h2>
                <p>Your submission for <strong>{task_title}</strong> has been reviewed.</p>
            </div>
            
            <div style="background-color: {status_color}15; border-left: 4px solid {status_color}; padding: 20px; border-radius: 4px; margin: 20px 0;">
                <h3 style="margin-top: 0; color: {status_color};">{status_text}</h3>
                <p style="font-size: 24px; margin: 10px 0; font-weight: bold;">Score: {score}/{max_score}</p>
            </div>
            
            <div style="background-color: #fff; border: 1px solid #ecf0f1; border-radius: 8px; padding: 20px; margin: 20px 0;">
                <h3 style="margin-top: 0; color: #2c3e50;">📋 Detailed Feedback:</h3>
                <ul style="line-height: 1.8; padding-left: 20px;">
                    {feedback_html}
                </ul>
            </div>
            
            <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #ecf0f1;">
                <p>{'Great work! Keep it up!' if passed else 'Please review the feedback and improve your work.'}</p>
                <p style="color: #7f8c8d; font-size: 14px;">
                    Best regards,<br>
                    Intern Management System
                </p>
            </div>
        </body>
        </html>
        """
        
        return self._send_html_email(to_email, subject, html_body)
    
    def send_certificate_email(
        self,
        to_email: str,
        intern_name: str,
        appreciation_text: str,
        has_badge: bool,
        pdf_url: str,
        pdf_bytes: Optional[bytes] = None
    ) -> dict:
        """
        Send internship certificate email with PDF attachment.
        
        Args:
            to_email: Intern's email address
            intern_name: Name of intern
            appreciation_text: Personalized appreciation message
            has_badge: Whether certificate includes distinction badge
            pdf_url: Supabase URL to download PDF
            pdf_bytes: Optional PDF content to attach
        
        Returns:
            Dict with status and message
        """
        badge_text = " with Distinction" if has_badge else ""
        subject = f"🎓 Internship Certificate{badge_text} - Congratulations!"
        
        badge_banner = ""
        if has_badge:
            badge_banner = """
            <div style="background: linear-gradient(135deg, #d4af37, #f9e076); 
                        padding: 15px; 
                        border-radius: 8px; 
                        text-align: center; 
                        margin: 20px 0;">
                <h3 style="margin: 0; color: #654321;">🏅 Certificate of Distinction</h3>
            </div>
            """
        
        html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px;">
            <div style="background-color: #f8f9fa; padding: 30px; border-radius: 8px; text-align: center; margin-bottom: 20px;">
                <h1 style="color: #27ae60; margin: 0 0 10px 0;">🎓 Congratulations!</h1>
                <h2 style="color: #2c3e50; margin: 0;">{intern_name}</h2>
            </div>
            
            {badge_banner}
            
            <div style="background-color: #fff; padding: 20px; border: 2px solid #27ae60; border-radius: 8px; margin: 20px 0;">
                <p style="font-size: 16px; line-height: 1.8;">{appreciation_text}</p>
            </div>
            
            <div style="background-color: #e8f5e9; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <h3 style="margin-top: 0; color: #2c3e50;">📄 Your Certificate</h3>
                <p>Your official internship certificate is attached to this email and available for download.</p>
                <p style="text-align: center; margin: 20px 0;">
                    <a href="{pdf_url}" 
                       style="background-color: #27ae60; 
                              color: white; 
                              padding: 12px 30px; 
                              text-align: center; 
                              text-decoration: none; 
                              display: inline-block; 
                              border-radius: 6px;
                              font-weight: bold;">
                        📥 Download Certificate
                    </a>
                </p>
                <p style="font-size: 14px; color: #666;">You can print this certificate or save it as PDF for your records.</p>
            </div>
            
            <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #ecf0f1; text-align: center;">
                <p>We wish you all the best in your future endeavors!</p>
                <p style="color: #7f8c8d; font-size: 14px;">
                    Best regards,<br>
                    Intern Management Team
                </p>
            </div>
        </body>
        </html>
        """
        
        # Attach PDF if provided
        attachments = []
        if pdf_bytes:
            attachments.append({
                'content': pdf_bytes,
                'filename': f'{intern_name.replace(" ", "_")}_Certificate.pdf',
                'mime_type': 'application/pdf'
            })
        
        return self._send_html_email(to_email, subject, html_body, attachments)
    
    def send_deadline_reminder_email(
        self,
        to_email: str,
        intern_name: str,
        task_title: str,
        deadline: str
    ) -> dict:
        """
        Send deadline reminder email (text only).
        """
        subject = f"⏰ Reminder: Task Due Tomorrow - {task_title}"
        
        html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px;">
            <div style="background-color: #fff3cd; border-left: 4px solid #ffc107; padding: 20px; border-radius: 4px; margin-bottom: 20px;">
                <h2 style="color: #856404; margin-top: 0;">⏰ Deadline Reminder</h2>
            </div>
            
            <p>Hello {intern_name},</p>
            <p>This is a friendly reminder that your task <strong>{task_title}</strong> is due <strong style="color: #e74c3c;">tomorrow</strong>.</p>
            
            <div style="background-color: #fff3cd; padding: 15px; border-radius: 8px; margin: 20px 0;">
                <p style="margin: 0; font-size: 18px;"><strong>📅 Deadline: {deadline}</strong></p>
            </div>
            
            <p>Please make sure to submit your work before the deadline to avoid penalties.</p>
            
            <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #ecf0f1;">
                <p style="color: #7f8c8d; font-size: 14px;">
                    Best regards,<br>
                    Intern Management System
                </p>
            </div>
        </body>
        </html>
        """
        
        return self._send_html_email(to_email, subject, html_body)
    
    def _send_html_email(
        self,
        to_email: str,
        subject: str,
        html_body: str,
        attachments: Optional[List[dict]] = None
    ) -> dict:
        """
        Internal method to send HTML email via SMTP.
        
        Args:
            to_email: Recipient email
            subject: Email subject
            html_body: HTML content
            attachments: Optional list of dicts with 'content' (bytes), 'filename', 'mime_type'
        
        Returns:
            Dict with status and message
        """
        try:
            # Create message
            msg = MIMEMultipart('mixed')
            msg['Subject'] = subject
            msg['From'] = self.sender_email
            msg['To'] = to_email
            
            # Attach HTML body
            html_part = MIMEText(html_body, 'html')
            msg.attach(html_part)
            
            # Attach files if provided
            if attachments:
                for attachment in attachments:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(attachment['content'])
                    encoders.encode_base64(part)
                    part.add_header(
                        'Content-Disposition',
                        f'attachment; filename={attachment["filename"]}'
                    )
                    part.add_header('Content-Type', attachment.get('mime_type', 'application/pdf'))
                    msg.attach(part)
            
            # Connect and send
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            if self.use_tls:
                server.starttls()
            
            server.login(self.sender_email, self.sender_password)
            server.send_message(msg)
            server.quit()
            
            return {
                'status': 'success',
                'message': f'Email sent successfully to {to_email}'
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Failed to send email: {str(e)}'
            }


# Global email service instance
email_service = None


def get_email_service(config):
    """Get or create global email service instance."""
    global email_service
    if email_service is None:
        email_service = EmailService(config)
    return email_service
