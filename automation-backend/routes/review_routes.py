from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
import os
from services.automation_service import get_automation_service
from services.email_service import get_email_service
from config import MCP_SERVERS_CONFIG, EMAIL_CONFIG, UPLOAD_FOLDER

review_bp = Blueprint('review', __name__, url_prefix='/api/review')


@review_bp.route('/submit-task', methods=['POST'])
def review_task_submission():
    """
    Review intern's task submission and send results email.
    
    Form data:
        - file: ZIP file with submission
        - task_id: Task ID
        - task_title: Task title
        - intern_name: Intern's name
        - intern_email: Intern's email
        - task_requirements: JSON string with requirements
        - scoring_rubric: JSON string with rubric
    
    Returns:
        JSON with review results
    """
    try:
        # Check if file was uploaded
        if 'file' not in request.files:
            return jsonify({
                'status': 'error',
                'message': 'No file uploaded'
            }), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({
                'status': 'error',
                'message': 'No file selected'
            }), 400
        
        # Save uploaded ZIP file
        filename = secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(file_path)
        
        # Get form data
        task_id = request.form.get('task_id')
        task_title = request.form.get('task_title')
        intern_name = request.form.get('intern_name')
        intern_email = request.form.get('intern_email')
        
        import json
        task_requirements = json.loads(request.form.get('task_requirements', '{}'))
        scoring_rubric = json.loads(request.form.get('scoring_rubric', '{}'))
        
        # Prepare review data
        review_data = {
            'task_id': task_id,
            'zip_file_path': file_path,
            'task_requirements': task_requirements,
            'scoring_rubric': scoring_rubric
        }
        
        # Review submission via MCP automation
        automation = get_automation_service(MCP_SERVERS_CONFIG)
        review_result = automation.review_submission(review_data)
        
        if review_result['status'] != 'success':
            return jsonify(review_result), 500
        
        # Send review results email to intern
        email_svc = get_email_service(EMAIL_CONFIG)
        email_result = email_svc.send_review_complete_email(
            to_email=intern_email,
            intern_name=intern_name,
            task_title=task_title,
            score=review_result['total_score'],
            max_score=review_result['max_score'],
            passed=review_result['pass'],
            feedback=review_result['feedback']
        )
        
        # Clean up uploaded file
        try:
            os.remove(file_path)
        except:
            pass
        
        return jsonify({
            'status': 'success',
            'review_results': review_result,
            'email_sent': email_result['status'] == 'success'
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500
