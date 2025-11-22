from flask import Blueprint, request, jsonify
from services.automation_service import get_automation_service
from services.email_service import get_email_service
from services.pdf_service import get_pdf_service
from services.supabase_service import get_supabase_service
from config import MCP_SERVERS_CONFIG, EMAIL_CONFIG, PDF_CONFIG, SUPABASE_CONFIG
from datetime import datetime

task_bp = Blueprint('tasks', __name__, url_prefix='/api/tasks')


@task_bp.route('/generate-report', methods=['POST'])
def generate_task_report():
    """
    Generate task report HTML, convert to PDF, upload to Supabase, send email.
    
    Request body:
    {
        "task_id": "TSK-001",
        "title": "Task Title",
        "description": "Description",
        "resources": ["resource1", "resource2"],
        "resource_files": [
            {"url": "https://supabase.co/.../file1.pdf", "name": "Design Doc"}
        ],
        "attachments_metadata": [{"filename": "file.pdf", "size": "2MB", "type": "PDF"}],
        "output_required": "Output description",
        "deadline": "2025-12-01",
        "assigned_to": [{"name": "Alice", "email": "alice@example.com"}],
        "assigned_by": "Mentor Name",
        "assigned_date": "2025-11-22"
    }
    """
    try:
        data = request.json
        
        # Extract intern data
        interns = data.get('assigned_to', [])
        intern_names = [intern['name'] for intern in interns]
        intern_emails = [intern['email'] for intern in interns]
        
        # Combine text resources and file resources
        all_resources = data.get('resources', [])
        resource_files = data.get('resource_files', [])
        
        # Add resource file names to resources list
        for rf in resource_files:
            all_resources.append(f"{rf['name']} (File)")
        
        # Prepare task data for MCP
        task_data = {
            'task_id': data['task_id'],
            'title': data['title'],
            'description': data['description'],
            'resources': all_resources,
            'attachments_metadata': data.get('attachments_metadata', []),
            'output_required': data['output_required'],
            'deadline': data['deadline'],
            'assigned_to': intern_names,
            'assigned_by': data['assigned_by'],
            'assigned_date': data['assigned_date']
        }
        
        # 1. Generate report HTML via MCP automation
        automation = get_automation_service(MCP_SERVERS_CONFIG)
        report_result = automation.generate_task_report(task_data)
        
        if report_result['status'] != 'success':
            return jsonify(report_result), 500
        
        # 2. Convert HTML to PDF
        pdf_svc = get_pdf_service(PDF_CONFIG)
        pdf_bytes = pdf_svc.html_to_pdf(report_result['report_html'])
        
        if not pdf_bytes:
            return jsonify({
                'status': 'error',
                'message': 'Failed to convert HTML to PDF'
            }), 500
        
        # 3. Upload PDF to Supabase
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{data['task_id']}_report_{timestamp}.pdf"
        
        supabase_svc = get_supabase_service(SUPABASE_CONFIG)
        upload_result = supabase_svc.upload_pdf(
            pdf_content=pdf_bytes,
            filename=filename,
            folder='reports'
        )
        
        if upload_result['status'] != 'success':
            return jsonify(upload_result), 500
        
        # 4. Prepare resource links for email
        resource_links = []
        if resource_files:
            for rf in resource_files:
                resource_links.append({
                    'name': rf['name'],
                    'url': rf['url']
                })
        
        # 5. Send emails to all assigned interns
        email_svc = get_email_service(EMAIL_CONFIG)
        email_results = []
        
        for intern_name, intern_email in zip(intern_names, intern_emails):
            email_result = email_svc.send_task_assignment_email(
                to_email=intern_email,
                intern_name=intern_name,
                task_title=data['title'],
                deadline=data['deadline'],
                pdf_url=upload_result['public_url'],
                pdf_bytes=pdf_bytes,
                resource_links=resource_links
            )
            email_results.append({
                'intern': intern_name,
                'email': intern_email,
                'status': email_result['status']
            })
        
        return jsonify({
            'status': 'success',
            'report_html': report_result['report_html'],
            'pdf_url': upload_result['public_url'],
            'pdf_path': upload_result['path'],
            'emails_sent': email_results
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@task_bp.route('/send-deadline-reminder', methods=['POST'])
def send_deadline_reminder():
    """
    Send deadline reminder email to intern.
    
    Request body:
    {
        "intern_name": "Alice",
        "intern_email": "alice@example.com",
        "task_title": "Task Title",
        "deadline": "2025-12-01"
    }
    """
    try:
        data = request.json
        
        email_svc = get_email_service(EMAIL_CONFIG)
        result = email_svc.send_deadline_reminder_email(
            to_email=data['intern_email'],
            intern_name=data['intern_name'],
            task_title=data['task_title'],
            deadline=data['deadline']
        )
        
        return jsonify(result), 200 if result['status'] == 'success' else 500
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500
