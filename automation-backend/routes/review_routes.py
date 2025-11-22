from flask import Blueprint, request, jsonify
import tempfile
import requests
import os
from services.automation_service import get_automation_service
from services.email_service import get_email_service
from config import MCP_SERVERS_CONFIG, EMAIL_CONFIG

review_bp = Blueprint('review', __name__, url_prefix='/api/review')


@review_bp.route('/submit-task', methods=['POST'])
def submit_task():
    """
    Review task submission.
    Accepts either:
    1. Direct file upload (multipart/form-data with 'file')
    2. Supabase URL (JSON with 'file_url')
    """
    try:
        # Check if file URL provided (Supabase approach)
        if request.is_json:
            data = request.json
            file_url = data.get('file_url')
            
            if not file_url:
                return jsonify({
                    'status': 'error',
                    'message': 'file_url is required'
                }), 400
            
            # Download file from Supabase URL
            temp_zip_path = download_file_from_url(file_url)
            if not temp_zip_path:
                return jsonify({
                    'status': 'error',
                    'message': 'Failed to download file from URL'
                }), 500
            
            task_id = data.get('task_id')
            task_title = data.get('task_title')
            intern_name = data.get('intern_name')
            intern_email = data.get('intern_email')
            task_requirements = data.get('task_requirements')
            scoring_rubric = data.get('scoring_rubric')
        
        # Check if direct file upload (original approach)
        elif 'file' in request.files:
            file = request.files['file']
            
            if file.filename == '':
                return jsonify({
                    'status': 'error',
                    'message': 'No file selected'
                }), 400
            
            # Save uploaded file temporarily
            temp_zip_path = save_uploaded_file(file)
            
            task_id = request.form.get('task_id')
            task_title = request.form.get('task_title')
            intern_name = request.form.get('intern_name')
            intern_email = request.form.get('intern_email')
            task_requirements = request.form.get('task_requirements')
            scoring_rubric = request.form.get('scoring_rubric')
        
        else:
            return jsonify({
                'status': 'error',
                'message': 'Either file or file_url must be provided'
            }), 400
        
        # Parse JSON strings
        import json
        task_requirements = json.loads(task_requirements) if isinstance(task_requirements, str) else task_requirements
        scoring_rubric = json.loads(scoring_rubric) if isinstance(scoring_rubric, str) else scoring_rubric
        
        # Call MCP automation service
        automation = get_automation_service(MCP_SERVERS_CONFIG)
        review_result = automation.review_task_submission(
            task_id=task_id,
            zip_file_path=temp_zip_path,
            task_requirements=task_requirements,
            scoring_rubric=scoring_rubric
        )
        
        if review_result['status'] != 'success':
            return jsonify(review_result), 500
        
        # Send email with review results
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
        
        # Clean up temporary file
        try:
            os.unlink(temp_zip_path)
        except Exception as e:
            print(f"Warning: Failed to delete temp file: {e}")
        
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


def download_file_from_url(url: str) -> str:
    """
    Download file from URL (e.g., Supabase) to temporary location.
    Returns path to downloaded file.
    """
    try:
        # Create temporary file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.zip')
        temp_path = temp_file.name
        temp_file.close()
        
        # Download file from URL
        response = requests.get(url, stream=True, timeout=60)
        response.raise_for_status()
        
        # Save to temporary file
        with open(temp_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print(f"✅ Downloaded file from {url} to {temp_path}")
        return temp_path
        
    except Exception as e:
        print(f"❌ Error downloading file: {e}")
        return None


def save_uploaded_file(file) -> str:
    """
    Save uploaded file to temporary location.
    Returns path to saved file.
    """
    try:
        # Create temporary file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.zip')
        temp_path = temp_file.name
        temp_file.close()
        
        # Save uploaded file
        file.save(temp_path)
        
        print(f"✅ Saved uploaded file to {temp_path}")
        return temp_path
        
    except Exception as e:
        print(f"❌ Error saving file: {e}")
        return None
