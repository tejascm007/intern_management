import asyncio
import sys
from pathlib import Path

# Add client to path
sys.path.insert(0, str(Path(__file__).parent / "client"))

from client import generate_task_report_html, generate_certificate_html, review_submission
from config import SERVERS_CONFIG


async def test_task_report():
    """Test task report generation."""
    print("\n" + "="*60)
    print("TEST 1: Task Report Generation")
    print("="*60)
    
    task_data = {
        "task_id": "TSK-001",
        "title": "Build Responsive Landing Page",
        "description": "Create a modern, responsive landing page using HTML, CSS, and JavaScript. The page should work seamlessly across desktop, tablet, and mobile devices.",
        "resources": [
            "Design mockup (Figma)",
            "Brand style guide",
            "Image assets folder"
        ],
        "attachments_metadata": [
            {"filename": "design-mockup.pdf", "size": "2.5MB", "type": "PDF"},
            {"filename": "style-guide.pdf", "size": "1.2MB", "type": "PDF"},
            {"filename": "assets.zip", "size": "5.8MB", "type": "ZIP"}
        ],
        "output_required": "Complete HTML/CSS/JS files in a ZIP archive. Should include responsive design, smooth animations, and optimized images.",
        "deadline": "2025-11-30",
        "assigned_to": ["Alice Johnson", "Bob Smith"],
        "assigned_by": "Dr. Sarah Williams",
        "assigned_date": "2025-11-22"
    }
    
    result = await generate_task_report_html(task_data, SERVERS_CONFIG)
    
    if result['status'] == 'success':
        print("✅ Task report generated successfully!")
        print(f"📄 HTML length: {len(result['report_html'])} characters")
        
        # Save to file for inspection
        with open("test_task_report.html", "w", encoding="utf-8") as f:
            f.write(result['report_html'])
        print("💾 Saved to: test_task_report.html")
    else:
        print(f"❌ Error: {result.get('error_message')}")
    
    return result


async def test_certificate_with_badge():
    """Test certificate generation WITH badge."""
    print("\n" + "="*60)
    print("TEST 2: Certificate Generation (WITH BADGE)")
    print("="*60)
    
    cert_data = {
        "intern_title": "Ms.",
        "intern_name": "YOGITA BABU NAIK",
        "internship_id": "I-0187",
        "organization_name": "IITM PRAVARTAK TECHNOLOGIES FOUNDATION",
        "start_date": "2024-10-21",
        "end_date": "2025-04-20",
        "project_domain": "DATA DETONATER",
        "overall_score": 8.5,
        "threshold": 7.0,
        "company_name": "IITM PRAVARTAK",
        "company_tagline": "CATALYSING INNOVATION",
        "reference_number": "INT/OFFER/25-26/0187-CERT",
        "signatory_name": "G VEERARAGHAVAN",
        "signatory_designation": "CHIEF OPERATIONS OFFICER",
        "company_address": "B5-01, 5th Floor, Block B, Kanagam Road, IIT Madras Research Park, Taramani, Chennai-600 113",
        "company_registration": "CIN: U73100TN2020NPL135863"
    }
    
    result = await generate_certificate_html(cert_data, SERVERS_CONFIG)
    
    if result['status'] == 'success':
        print("✅ Certificate generated successfully!")
        print(f"🏅 Has badge: {result['has_badge']}")
        print(f"💬 Appreciation: {result['appreciation_text'][:100]}...")
        print(f"📄 HTML length: {len(result['certificate_html'])} characters")
        
        # Save to file
        with open("test_certificate_with_badge.html", "w", encoding="utf-8") as f:
            f.write(result['certificate_html'])
        print("💾 Saved to: test_certificate_with_badge.html")
    else:
        print(f"❌ Error: {result.get('error_message')}")
    
    return result


async def test_certificate_without_badge():
    """Test certificate generation WITHOUT badge."""
    print("\n" + "="*60)
    print("TEST 3: Certificate Generation (WITHOUT BADGE)")
    print("="*60)
    
    cert_data = {
        "intern_title": "Mr.",
        "intern_name": "JOHN DOE",
        "internship_id": "I-0188",
        "organization_name": "IITM PRAVARTAK TECHNOLOGIES FOUNDATION",
        "start_date": "2024-10-21",
        "end_date": "2025-04-20",
        "project_domain": "WEB DEVELOPMENT",
        "overall_score": 6.5,  # Below threshold
        "threshold": 7.0,
        "company_name": "IITM PRAVARTAK",
        "company_tagline": "CATALYSING INNOVATION",
        "signatory_name": "G VEERARAGHAVAN",
        "signatory_designation": "CHIEF OPERATIONS OFFICER"
    }
    
    result = await generate_certificate_html(cert_data, SERVERS_CONFIG)
    
    if result['status'] == 'success':
        print("✅ Certificate generated successfully!")
        print(f"🏅 Has badge: {result['has_badge']}")
        print(f"💬 Appreciation: {result['appreciation_text'][:100]}...")
        
        # Save to file
        with open("test_certificate_without_badge.html", "w", encoding="utf-8") as f:
            f.write(result['certificate_html'])
        print("💾 Saved to: test_certificate_without_badge.html")
    else:
        print(f"❌ Error: {result.get('error_message')}")
    
    return result


async def test_review():
    """Test task submission review."""
    print("\n" + "="*60)
    print("TEST 4: Task Submission Review")
    print("="*60)
    print("⚠️  Note: You need to create a test ZIP file for this test")
    print("    Create 'test_submission.zip' with sample PDF/DOCX files")
    
    # Check if test file exists
    test_zip = Path("test_submission.zip")
    if not test_zip.exists():
        print("❌ test_submission.zip not found. Skipping review test.")
        return None
    
    review_data = {
        "task_id": "TSK-001",
        "zip_file_path": str(test_zip),
        "task_requirements": {
            "required_keywords": ["html", "css", "responsive", "design"],
            "min_word_count": 500,
            "required_sections": ["introduction", "implementation", "conclusion"],
            "expected_file_types": [".pdf", ".docx"],
            "expected_file_count": 2
        },
        "scoring_rubric": {
            "keyword_points": 20,
            "content_length_points": 15,
            "sections_points": 25,
            "file_compliance_points": 20,
            "completeness_points": 20,
            "passing_score": 70
        }
    }
    
    result = await review_submission(review_data, SERVERS_CONFIG)
    
    if result['status'] == 'success':
        print("✅ Review completed successfully!")
        print(f"📊 Total Score: {result['total_score']}/{result['max_score']}")
        print(f"{'✅ PASSED' if result['pass'] else '❌ FAILED'}")
        print("\n📋 Feedback:")
        for feedback in result['feedback']:
            print(f"  {feedback}")
        print("\n📈 Breakdown:")
        for category, details in result['breakdown'].items():
            print(f"  {category}: {details['score']}/{details['max']}")
    else:
        print(f"❌ Error: {result.get('error_message')}")
    
    return result


async def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("INTERN AUTOMATION MCP SERVERS - TEST SUITE")
    print("="*60)
    
    try:
        # Test 1: Task Report
        await test_task_report()
        
        # Test 2: Certificate with badge
        await test_certificate_with_badge()
        
        # Test 3: Certificate without badge
        await test_certificate_without_badge()
        
        # Test 4: Review (optional - needs test file)
        await test_review()
        
        print("\n" + "="*60)
        print("✅ ALL TESTS COMPLETED")
        print("="*60)
        print("\nCheck the generated HTML files:")
        print("  - test_task_report.html")
        print("  - test_certificate_with_badge.html")
        print("  - test_certificate_without_badge.html")
        print("\nOpen them in a browser to verify the output!")
        
    except Exception as e:
        print(f"\n❌ Test suite failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
