# Test Reports

This directory contains test reports and coverage data for both backend and frontend tests.

## Report Structure

```
test-reports/
├── backend/
│   ├── html/
│   │   └── report.html              # HTML test report
│   ├── coverage/
│   │   ├── html/                    # HTML coverage report
│   │   │   └── index.html
│   │   └── coverage.json            # JSON coverage data
│   └── reports/
│       └── junit.xml                # JUnit XML report
├── frontend/
│   ├── test-results.html            # HTML test report
│   └── coverage/
│       └── index.html               # HTML coverage report
└── pdf-reports/                     # PDF versions (if generated)
```

## Viewing Reports

### Backend Reports

**Test Report:**
```bash
open test-reports/backend/html/report.html
```

**Coverage Report:**
```bash
open test-reports/backend/coverage/html/index.html
```

### Frontend Reports

**Test Report:**
```bash
open test-reports/frontend/test-results.html
```

**Coverage Report:**
```bash
open test-reports/frontend/coverage/index.html
```

## Generating PDF Reports

To generate PDF reports from HTML, install WeasyPrint dependencies:

**macOS:**
```bash
brew install pango gdk-pixbuf libffi
```

Then run:
```bash
python3 generate_test_reports.py
```

**Note:** PDF generation requires system libraries. HTML reports are always available and can be opened in any browser.

## Test Summary

### Backend Tests
- **Total Tests:** 65
- **Coverage:** 50%
- **Status:** ✅ All passing

### Frontend Tests
- **Total Tests:** 7
- **Coverage:** ~0.13% (low due to SvelteKit generated files)
- **Status:** ✅ All passing

## Running Tests with Coverage

### Backend
```bash
cd backend
source venv/bin/activate
export DATABASE_URL="sqlite:///:memory:"
export SECRET_KEY="test-secret-key"
pytest tests/ --cov=app --cov-report=html:../test-reports/backend/coverage/html --html=../test-reports/backend/html/report.html --self-contained-html
```

### Frontend
```bash
cd frontend
npm run test:coverage
```

### All Tests
```bash
./run_all_tests.sh
```

## Last Generated

Reports are generated automatically when tests are run. Check file timestamps for the most recent report.

