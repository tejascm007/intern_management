# Report Certificate Server Main
from fastmcp import FastMCP
from datetime import datetime
from typing import Dict, List, Optional, Any

# Initialize FastMCP
mcp = FastMCP("ReportCertificateServer")


@mcp.tool()
def generate_task_report(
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
) -> Dict[str, str]:
    """
    Generate a clean, professional HTML task report compatible with xhtml2pdf.
    """
    
    # Format assigned interns
    interns_list = ", ".join(assigned_to)
    
    # Format resources
    resources_html = ""
    if resources:
        for i, resource in enumerate(resources, 1):
            resources_html += f'<tr><td style="padding: 10px; border-bottom: 1px solid #e0e0e0;">{i}. {resource}</td></tr>'
    else:
        resources_html = '<tr><td style="padding: 10px; text-align: center; color: #999;">No resources provided</td></tr>'
    
    # Format attachments
    attachments_html = ""
    if attachments_metadata:
        for attachment in attachments_metadata:
            attachments_html += f'''
            <tr>
                <td style="padding: 10px; border-bottom: 1px solid #e0e0e0;">
                    <strong>{attachment.get('filename', 'Unknown')}</strong><br/>
                    <span style="color: #666; font-size: 12px;">{attachment.get('type', 'File')} • {attachment.get('size', 'N/A')}</span>
                </td>
            </tr>
            '''
    else:
        attachments_html = '<tr><td style="padding: 10px; text-align: center; color: #999;">No attachments</td></tr>'
    
    html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8"/>
    <title>Task Report - {task_id}</title>
    <style>
        @page {{
            size: A4;
            margin: 2cm;
        }}
        body {{
            font-family: Arial, Helvetica, sans-serif;
            font-size: 11pt;
            line-height: 1.6;
            color: #333;
        }}
        .header {{
            text-align: center;
            margin-bottom: 30px;
            padding-bottom: 20px;
            border-bottom: 3px solid #2196F3;
        }}
        .header h1 {{
            color: #2196F3;
            font-size: 28pt;
            margin: 0 0 10px 0;
        }}
        .task-id {{
            background-color: #2196F3;
            color: white;
            padding: 8px 20px;
            display: inline-block;
            font-size: 11pt;
            font-weight: bold;
        }}
        .section {{
            margin-bottom: 25px;
            page-break-inside: avoid;
        }}
        .section-title {{
            background-color: #2196F3;
            color: white;
            padding: 10px 15px;
            font-size: 14pt;
            font-weight: bold;
            margin-bottom: 15px;
        }}
        .content-box {{
            background-color: #f5f5f5;
            padding: 15px;
            border-left: 4px solid #2196F3;
            margin-bottom: 10px;
        }}
        .info-table {{
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 15px;
        }}
        .info-table td {{
            padding: 10px;
            border: 1px solid #e0e0e0;
        }}
        .info-label {{
            background-color: #f5f5f5;
            font-weight: bold;
            color: #2196F3;
            width: 30%;
        }}
        .deadline-box {{
            background-color: #ff5722;
            color: white;
            padding: 15px;
            text-align: center;
            font-size: 14pt;
            font-weight: bold;
            margin: 20px 0;
        }}
        .resource-table {{
            width: 100%;
            border-collapse: collapse;
            background-color: white;
            border: 1px solid #e0e0e0;
        }}
        .footer {{
            margin-top: 40px;
            padding-top: 20px;
            border-top: 2px solid #e0e0e0;
            text-align: center;
            color: #666;
            font-size: 9pt;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>TASK ASSIGNMENT REPORT</h1>
        <div class="task-id">{task_id}</div>
    </div>
    
    <div class="section">
        <div class="section-title">TASK TITLE</div>
        <div style="font-size: 18pt; font-weight: bold; color: #2196F3; padding: 10px 0;">{title}</div>
    </div>
    
    <div class="section">
        <div class="section-title">DESCRIPTION</div>
        <div class="content-box">{description}</div>
    </div>
    
    <div class="deadline-box">
        DEADLINE: {deadline}
    </div>
    
    <div class="section">
        <div class="section-title">ASSIGNMENT DETAILS</div>
        <table class="info-table">
            <tr>
                <td class="info-label">Assigned To</td>
                <td>{interns_list}</td>
            </tr>
            <tr>
                <td class="info-label">Assigned By</td>
                <td>{assigned_by}</td>
            </tr>
            <tr>
                <td class="info-label">Assignment Date</td>
                <td>{assigned_date}</td>
            </tr>
        </table>
    </div>
    
    <div class="section">
        <div class="section-title">RESOURCES</div>
        <table class="resource-table">
            {resources_html}
        </table>
    </div>
    
    <div class="section">
        <div class="section-title">ATTACHMENTS</div>
        <table class="resource-table">
            {attachments_html}
        </table>
    </div>
    
    <div class="section">
        <div class="section-title">EXPECTED OUTPUT</div>
        <div class="content-box">{output_required}</div>
    </div>
    
    <div class="footer">
        <p>Generated on {assigned_date}</p>
        <p><strong>Intern Management System</strong></p>
    </div>
</body>
</html>
    """
    
    return {
        'report_html': html_content,
        'status': 'success'
    }


@mcp.tool()
def generate_certificate(
    intern_title: str,
    intern_name: str,
    internship_id: str,
    organization_name: str,
    start_date: str,
    end_date: str,
    project_domain: str,
    overall_score: float,
    attendance_percentage: float,
    threshold: float,
    min_attendance: float,
    company_name: str,
    company_tagline: str = "",
    reference_number: str = "",
    signatory_name: str = "",
    signatory_designation: str = "",
    company_address: str = "",
    company_registration: str = ""
) -> Dict[str, Any]:
    """
    Generate a professional internship certificate with attendance validation.
    """
    
    # Determine badge (both score AND attendance must meet threshold)
    has_badge = (overall_score >= threshold) and (attendance_percentage >= min_attendance)
    
    # Badge section
    badge_html = ""
    if has_badge:
        badge_html = '''
        <div style="position: absolute; top: 50px; right: 50px; background-color: #FFD700; 
                    border: 3px solid #FFA500; padding: 15px; text-align: center; width: 120px;">
            <div style="font-size: 24pt; color: #FF6347;">★</div>
            <div style="font-size: 8pt; font-weight: bold; color: #333;">CERTIFICATE OF<br/>DISTINCTION</div>
        </div>
        '''
    
    appreciation_text = f"Congratulations on successfully completing your internship with {company_name}!"
    if has_badge:
        appreciation_text += " Your exceptional performance and excellent attendance have earned you a Certificate of Distinction."
    
    html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8"/>
    <title>Certificate - {intern_name}</title>
    <style>
        @page {{
            size: A4 landscape;
            margin: 1.5cm;
        }}
        body {{
            font-family: Georgia, serif;
            text-align: center;
            color: #333;
            position: relative;
        }}
        .certificate {{
            border: 15px solid #2196F3;
            padding: 40px;
            margin: 20px;
            position: relative;
        }}
        .inner-border {{
            border: 2px solid #e0e0e0;
            padding: 40px;
        }}
        .header {{
            margin-bottom: 30px;
        }}
        .company-name {{
            font-size: 32pt;
            font-weight: bold;
            color: #2196F3;
            margin-bottom: 5px;
        }}
        .company-tagline {{
            font-size: 10pt;
            color: #666;
            letter-spacing: 2px;
            text-transform: uppercase;
        }}
        .certificate-title {{
            font-size: 40pt;
            font-weight: bold;
            color: #2196F3;
            margin: 30px 0 20px 0;
            letter-spacing: 3px;
        }}
        .subtitle {{
            font-size: 14pt;
            color: #666;
            font-style: italic;
            margin-bottom: 30px;
        }}
        .intern-name {{
            font-size: 36pt;
            font-weight: bold;
            color: #2196F3;
            margin: 30px 0;
            text-transform: uppercase;
            border-bottom: 3px solid #2196F3;
            display: inline-block;
            padding-bottom: 10px;
        }}
        .details {{
            font-size: 12pt;
            line-height: 2;
            color: #555;
            margin: 30px 0;
        }}
        .details strong {{
            color: #2196F3;
        }}
        .signature-section {{
            margin-top: 60px;
        }}
        .signature-box {{
            display: inline-block;
            width: 250px;
            margin: 0 40px;
        }}
        .signature-line {{
            border-top: 2px solid #333;
            margin-bottom: 10px;
            padding-top: 40px;
        }}
        .signature-name {{
            font-weight: bold;
            font-size: 12pt;
            margin-bottom: 3px;
        }}
        .signature-designation {{
            font-size: 10pt;
            color: #666;
        }}
        .footer {{
            margin-top: 40px;
            font-size: 9pt;
            color: #999;
        }}
        .reference {{
            position: absolute;
            bottom: 30px;
            right: 50px;
            font-size: 9pt;
            color: #999;
        }}
    </style>
</head>
<body>
    <div class="certificate">
        {badge_html}
        <div class="inner-border">
            <div class="header">
                <div class="company-name">{company_name}</div>
                <div class="company-tagline">{company_tagline}</div>
            </div>
            
            <div class="certificate-title">CERTIFICATE OF COMPLETION</div>
            <div class="subtitle">This is to certify that</div>
            
            <div class="intern-name">{intern_title} {intern_name}</div>
            
            <div class="details">
                has successfully completed the internship program at<br/>
                <strong>{organization_name}</strong><br/>
                in the domain of <strong>{project_domain}</strong><br/>
                from <strong>{start_date}</strong> to <strong>{end_date}</strong><br/>
                <br/>
                <strong>Performance Score: {overall_score:.1f}/10</strong><br/>
                <strong>Attendance: {attendance_percentage:.1f}%</strong><br/>
                <br/>
                Internship ID: <strong>{internship_id}</strong>
            </div>
            
            <div class="signature-section">
                <div class="signature-box">
                    <div class="signature-line"></div>
                    <div class="signature-name">{signatory_name}</div>
                    <div class="signature-designation">{signatory_designation}</div>
                </div>
            </div>
            
            <div class="footer">
                <div style="height: 1px; background-color: #e0e0e0; width: 200px; margin: 20px auto;"></div>
                <div>{company_address}</div>
                <div>{company_registration}</div>
            </div>
        </div>
        
        <div class="reference">Ref: {reference_number or internship_id}</div>
    </div>
</body>
</html>
    """
    
    return {
        'certificate_html': html_content,
        'has_badge': has_badge,
        'appreciation_text': appreciation_text,
        'status': 'success'
    }


def format_date(date_str: str) -> str:
    """Convert YYYY-MM-DD to 'Month Day, Year' format."""
    try:
        date_obj = datetime.strptime(date_str, '%Y-%m-%d')
        return date_obj.strftime('%B %d, %Y')
    except:
        return date_str


if __name__ == "__main__":
    mcp.run()
