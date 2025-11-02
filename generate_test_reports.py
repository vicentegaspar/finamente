#!/usr/bin/env python3
"""
Script to generate PDF reports from HTML test and coverage reports.
Requires weasyprint: pip install weasyprint
"""

import os
import sys
from pathlib import Path
from datetime import datetime

try:
    from weasyprint import HTML
except (ImportError, OSError) as e:
    if isinstance(e, ImportError):
        print("⚠️  weasyprint not installed.")
        print("   Installing weasyprint...")
        os.system(f"{sys.executable} -m pip install weasyprint > /dev/null 2>&1")
        try:
            from weasyprint import HTML
        except OSError:
            print("\n❌ WeasyPrint requires system libraries.")
            print("\n📋 To install dependencies:")
            print("   macOS: brew install pango gdk-pixbuf libffi")
            print("   Linux: sudo apt-get install libpango-1.0-0 libgdk-pixbuf2.0-0")
            print("\n✅ HTML reports are available and can be opened in any browser.")
            sys.exit(0)
    else:
        print("❌ WeasyPrint cannot load required system libraries.")
        print("\n📋 To install dependencies:")
        print("   macOS: brew install pango gdk-pixbuf libffi")
        print("   Linux: sudo apt-get install libpango-1.0-0 libgdk-pixbuf2.0-0")
        print("\n✅ HTML reports are available in test-reports/ directory.")
        sys.exit(0)

def generate_pdf_from_html(html_path, pdf_path):
    """Convert HTML file to PDF."""
    try:
        print(f"📄 Converting {html_path} to PDF...")
        HTML(filename=str(html_path)).write_pdf(str(pdf_path))
        print(f"✅ Generated: {pdf_path}")
        return True
    except Exception as e:
        print(f"❌ Error converting {html_path}: {e}")
        return False

def main():
    """Generate PDF reports from HTML test reports."""
    script_dir = Path(__file__).parent
    reports_dir = script_dir / "test-reports"
    
    if not reports_dir.exists():
        print("❌ test-reports directory not found. Run tests first!")
        return
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Backend reports
    backend_html = reports_dir / "backend" / "html" / "report.html"
    backend_coverage_html = reports_dir / "backend" / "coverage" / "html" / "index.html"
    
    # Frontend reports
    frontend_html = reports_dir / "frontend" / "test-results.html"
    frontend_coverage_html = reports_dir / "frontend" / "coverage" / "index.html"
    
    pdfs_dir = reports_dir / "pdf-reports"
    pdfs_dir.mkdir(exist_ok=True)
    
    generated_pdfs = []
    
    # Convert backend test report
    if backend_html.exists():
        pdf_path = pdfs_dir / f"backend_test_report_{timestamp}.pdf"
        if generate_pdf_from_html(backend_html, pdf_path):
            generated_pdfs.append(pdf_path)
    
    # Convert backend coverage report
    if backend_coverage_html.exists():
        pdf_path = pdfs_dir / f"backend_coverage_{timestamp}.pdf"
        if generate_pdf_from_html(backend_coverage_html, pdf_path):
            generated_pdfs.append(pdf_path)
    
    # Convert frontend test report
    if frontend_html.exists():
        pdf_path = pdfs_dir / f"frontend_test_report_{timestamp}.pdf"
        if generate_pdf_from_html(frontend_html, pdf_path):
            generated_pdfs.append(pdf_path)
    
    # Convert frontend coverage report
    if frontend_coverage_html.exists():
        pdf_path = pdfs_dir / f"frontend_coverage_{timestamp}.pdf"
        if generate_pdf_from_html(frontend_coverage_html, pdf_path):
            generated_pdfs.append(pdf_path)
    
    if generated_pdfs:
        print(f"\n✅ Generated {len(generated_pdfs)} PDF report(s):")
        for pdf in generated_pdfs:
            print(f"   - {pdf}")
    else:
        print("\n⚠️  No HTML reports found to convert. Run tests first!")

if __name__ == "__main__":
    main()

