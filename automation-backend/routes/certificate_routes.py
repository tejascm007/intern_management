from flask import Blueprint, request, jsonify
from services.automation_service import get_automation_service
from services.email_service import get_email_service
from services.pdf_service import get_pdf_service
from services.supabase_service import get_supabase_service
from config import MCP_SERVERS_CONFIG, EMAIL_CONFIG, PDF_CONFIG, SUPABASE_CONFIG
from datetime import datetime

certificate_bp = Blueprint('certificates', __name__, url_prefix='/api/certificates')


@certificate_bp.route('/generate', methods=['POST'])
def generate_certificate():
    """
    Generate certificate HTML, convert to PDF, upload to Supabase, send email.
    
    Request body:
    {
        "intern_title": "Ms.",
        "intern_name": "Alice Johnson",
        "intern_email": "alice@example.com",
        "internship_id": "I-001",
        "organization_name": "Company Name",
        "start_date": "2024-10-01",
        "end_date": "2025-04-01",
        "project_domain": "Web Development",
        "overall_score": 8.5,
        "threshold": 7.0,
        "company_name": "Company Name",
        "company_tagline": "Innovation Starts Here",
        "signatory_name": "John Doe",
        "signatory_designation": "HR Manager",
        "company_address": "Company Address",
        "company_registration": "CIN: XXXXX"
    }
    """
    try:
        data = request.json
        
        # Validate attendance first
        attendance_percentage = data.get('attendance_percentage', 0)
        min_attendance = data.get('min_attendance_required', 80.0)
        
        if attendance_percentage < min_attendance:
            return jsonify({
                'status': 'error',
                'message': f'Certificate cannot be generated. Attendance ({attendance_percentage}%) is below minimum required ({min_attendance}%)',
                'attendance_percentage': attendance_percentage,
                'min_attendance_required': min_attendance
            }), 400

            
        data = request.json
        
        # 1. Generate certificate via MCP automation
        automation = get_automation_service(MCP_SERVERS_CONFIG)
        cert_result = automation.generate_certificate(data)
        
        if cert_result['status'] != 'success':
            return jsonify(cert_result), 500
        
        # 2. Convert HTML to PDF
        pdf_svc = get_pdf_service(PDF_CONFIG)
        pdf_bytes = pdf_svc.html_to_pdf(cert_result['certificate_html'])
        
        if not pdf_bytes:
            return jsonify({
                'status': 'error',
                'message': 'Failed to convert HTML to PDF'
            }), 500
        
        # 3. Upload PDF to Supabase
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{data['internship_id']}_certificate_{timestamp}.pdf"
        
        supabase_svc = get_supabase_service(SUPABASE_CONFIG)
        upload_result = supabase_svc.upload_pdf(
            pdf_content=pdf_bytes,
            filename=filename,
            folder='certificates'
        )
        
        if upload_result['status'] != 'success':
            return jsonify(upload_result), 500
        
        # 4. Send certificate email to intern
        email_svc = get_email_service(EMAIL_CONFIG)
        email_result = email_svc.send_certificate_email(
            to_email=data['intern_email'],
            intern_name=data['intern_name'],
            appreciation_text=cert_result['appreciation_text'],
            has_badge=cert_result['has_badge'],
            pdf_url=upload_result['public_url'],
            pdf_bytes=pdf_bytes
        )
        
        return jsonify({
            'status': 'success',
            'certificate_html': cert_result['certificate_html'],
            'pdf_url': upload_result['public_url'],
            'pdf_path': upload_result['path'],
            'has_badge': cert_result['has_badge'],
            'appreciation_text': cert_result['appreciation_text'],
            'email_sent': email_result['status'] == 'success'
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500
