# Review Server Main
from fastmcp import FastMCP
from markitdown import MarkItDown
import zipfile
from fastmcp import FastMCP
from markitdown import MarkItDown
import zipfile
import os
import tempfile
from typing import Dict, List, Optional, Any
from pathlib import Path

# Initialize FastMCP
mcp = FastMCP("ReviewServer")

# Initialize MarkItDown
md_converter = MarkItDown()

# File type categorization
DOCUMENT_TYPES = ['.pdf', '.docx', '.pptx', '.xlsx', '.csv', '.txt', '.md']
IMAGE_TYPES = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']
CODE_TYPES = [
    '.py', '.js', '.jsx', '.ts', '.tsx', '.html', '.css', '.scss',
    '.java', '.cpp', '.c', '.h', '.go', '.rs', '.rb', '.php',
    '.swift', '.kt', '.sh', '.bash', '.sql', '.json', '.xml', '.yaml', '.yml'
]
REVIEWABLE_TYPES = DOCUMENT_TYPES + IMAGE_TYPES

@mcp.tool()
def review_task_submission(
    task_id: str,
    zip_file_path: str,
    task_requirements: Dict[str, Any],
    scoring_rubric: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Review intern's task submission by extracting ZIP, reading files, and scoring.
    
    NOW INCLUDES:
    - Recognition of ALL file types
    - Content review for documents/images only
    - Validation of code file presence without reading
    """
    try:
        results = {
            'task_id': task_id,
            'files_processed': [],
            'files_validated': [],
            'files_skipped': [],
            'total_score': 0.0,
            'max_score': 100.0,
            'breakdown': {},
            'feedback': [],
            'pass': False,
            'status': 'success'
        }
        
        # Create temporary directory for extraction
        with tempfile.TemporaryDirectory() as temp_dir:
            # Extract ZIP
            try:
                with zipfile.ZipFile(zip_file_path, 'r') as zip_ref:
                    zip_ref.extractall(temp_dir)
            except Exception as e:
                return {
                    **results,
                    'status': 'error',
                    'error_message': f'Failed to extract ZIP: {str(e)}'
                }
            
            # Get all files (excluding system files)
            all_files = []
            for root, dirs, files in os.walk(temp_dir):
                for file in files:
                    if not file.startswith('.') and not file.startswith('__'):
                        all_files.append(os.path.join(root, file))
            
            if not all_files:
                results['feedback'].append('❌ No valid files found in submission')
                return results
            
            # Aggregate content from reviewable files
            aggregated_content = ""
            file_details = []
            
            for file_path in all_files:
                file_name = os.path.basename(file_path)
                file_ext = Path(file_path).suffix.lower()
                
                # Categorize file type
                if file_ext in CODE_TYPES:
                    # CODE FILE - Validate presence only
                    file_details.append({
                        'name': file_name,
                        'type': file_ext,
                        'category': 'code',
                        'status': 'validated',
                        'note': 'Code file - existence verified'
                    })
                    results['files_validated'].append(file_name)
                
                elif file_ext in REVIEWABLE_TYPES:
                    # DOCUMENT/IMAGE - Read and review
                    try:
                        result = md_converter.convert(file_path)
                        content = result.text_content
                        
                        aggregated_content += f"\n\n--- {file_name} ---\n\n"
                        aggregated_content += content
                        
                        file_details.append({
                            'name': file_name,
                            'type': file_ext,
                            'category': 'document' if file_ext in DOCUMENT_TYPES else 'image',
                            'word_count': len(content.split()),
                            'status': 'processed'
                        })
                        
                        results['files_processed'].append(file_name)
                        
                    except Exception as e:
                        file_details.append({
                            'name': file_name,
                            'type': file_ext,
                            'category': 'document',
                            'status': 'error',
                            'error': str(e)
                        })
                        results['feedback'].append(f'⚠️ Could not process {file_name}: {str(e)}')
                
                else:
                    # UNSUPPORTED TYPE
                    file_details.append({
                        'name': file_name,
                        'type': file_ext,
                        'category': 'unsupported',
                        'status': 'skipped'
                    })
                    results['files_skipped'].append(file_name)
            
            # Score the submission
            scoring_result = score_submission(
                content=aggregated_content,
                files=file_details,
                requirements=task_requirements,
                rubric=scoring_rubric
            )
            
            # Update results
            results['total_score'] = scoring_result['total_score']
            results['breakdown'] = scoring_result['breakdown']
            results['feedback'].extend(scoring_result['feedback'])
            results['pass'] = scoring_result['pass']
            results['file_details'] = file_details
        
        return results
        
    except Exception as e:
        return {
            'task_id': task_id,
            'files_processed': [],
            'files_validated': [],
            'files_skipped': [],
            'total_score': 0.0,
            'max_score': 100.0,
            'breakdown': {},
            'feedback': [f'❌ Error during review: {str(e)}'],
            'pass': False,
            'status': 'error',
            'error_message': str(e)
        }


def score_submission(
    content: str,
    files: List[Dict],
    requirements: Dict[str, Any],
    rubric: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Score the submission based on requirements and rubric.
    """
    feedback = []
    breakdown = {}
    total_score = 0.0
    
    # Get rubric values with defaults
    keyword_points = rubric.get('keyword_points', 20)
    content_length_points = rubric.get('content_length_points', 15)
    sections_points = rubric.get('sections_points', 25)
    file_compliance_points = rubric.get('file_compliance_points', 20)
    completeness_points = rubric.get('completeness_points', 20)
    passing_score = rubric.get('passing_score', 70)
    
    content_lower = content.lower()
    
    # 1. KEYWORD MATCHING
    required_keywords = requirements.get('required_keywords', [])
    if required_keywords:
        found_keywords = [kw for kw in required_keywords if kw.lower() in content_lower]
        keyword_score = (len(found_keywords) / len(required_keywords)) * keyword_points
        total_score += keyword_score
        breakdown['keywords'] = {
            'score': round(keyword_score, 2),
            'max': keyword_points,
            'found': len(found_keywords),
            'required': len(required_keywords)
        }
        
        if len(found_keywords) < len(required_keywords):
            missing = set(required_keywords) - set(found_keywords)
            feedback.append(f'⚠️ Missing keywords: {", ".join(missing)}')
        else:
            feedback.append('✅ All required keywords present')
    
    # 2. CONTENT LENGTH
    min_word_count = requirements.get('min_word_count', 0)
    if min_word_count > 0:
        word_count = len(content.split())
        if word_count >= min_word_count:
            length_score = content_length_points
            feedback.append(f'✅ Content length sufficient: {word_count} words')
        else:
            length_score = (word_count / min_word_count) * content_length_points
            feedback.append(f'⚠️ Content too short: {word_count}/{min_word_count} words')
        
        total_score += length_score
        breakdown['content_length'] = {
            'score': round(length_score, 2),
            'max': content_length_points,
            'word_count': word_count,
            'required': min_word_count
        }
    
    # 3. REQUIRED SECTIONS
    required_sections = requirements.get('required_sections', [])
    if required_sections:
        found_sections = [sec for sec in required_sections if sec.lower() in content_lower]
        sections_score = (len(found_sections) / len(required_sections)) * sections_points
        total_score += sections_score
        breakdown['sections'] = {
            'score': round(sections_score, 2),
            'max': sections_points,
            'found': len(found_sections),
            'required': len(required_sections)
        }
        
        if len(found_sections) < len(required_sections):
            missing = set(required_sections) - set(found_sections)
            feedback.append(f'⚠️ Missing sections: {", ".join(missing)}')
        else:
            feedback.append('✅ All required sections present')
    
    # 4. FILE COMPLIANCE
    expected_file_types = requirements.get('expected_file_types', [])
    expected_file_count = requirements.get('expected_file_count', 1)
    
    file_types_present = [f['type'] for f in files if f.get('status') == 'processed']
    file_count = len(files)
    
    file_compliance_score = 0.0
    
    # Check file count
    if file_count >= expected_file_count:
        file_compliance_score += file_compliance_points * 0.5
        feedback.append(f'✅ File count sufficient: {file_count} files')
    else:
        file_compliance_score += (file_count / expected_file_count) * file_compliance_points * 0.5
        feedback.append(f'⚠️ Insufficient files: {file_count}/{expected_file_count}')
    
    # Check file types
    if expected_file_types:
        matching_types = [ft for ft in expected_file_types if Any(ft.lower() == ftype.lower() for ftype in file_types_present)]
        if matching_types:
            file_compliance_score += (len(matching_types) / len(expected_file_types)) * file_compliance_points * 0.5
            feedback.append(f'✅ Expected file types found: {", ".join(matching_types)}')
        else:
            feedback.append(f'⚠️ Expected file types not found: {", ".join(expected_file_types)}')
    else:
        file_compliance_score += file_compliance_points * 0.5
    
    total_score += file_compliance_score
    breakdown['file_compliance'] = {
        'score': round(file_compliance_score, 2),
        'max': file_compliance_points,
        'file_count': file_count,
        'expected_count': expected_file_count
    }
    
    # 5. OVERALL COMPLETENESS
    # Award completeness points based on overall submission quality
    if len(files) > 0 and content.strip():
        completeness_score = completeness_points
        feedback.append('✅ Submission is complete with content')
    else:
        completeness_score = 0
        feedback.append('❌ Submission appears incomplete')
    
    total_score += completeness_score
    breakdown['completeness'] = {
        'score': round(completeness_score, 2),
        'max': completeness_points
    }
    
    # Determine pass/fail
    pass_status = total_score >= passing_score
    
    if pass_status:
        feedback.insert(0, f'✅ PASSED - Score: {round(total_score, 2)}/{100}')
    else:
        feedback.insert(0, f'❌ FAILED - Score: {round(total_score, 2)}/{100} (Required: {passing_score})')
    
    return {
        'total_score': round(total_score, 2),
        'breakdown': breakdown,
        'feedback': feedback,
        'pass': pass_status
    }


if __name__ == "__main__":
    mcp.run()
