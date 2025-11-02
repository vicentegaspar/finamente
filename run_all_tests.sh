#!/bin/bash

# Script to run all tests (backend and frontend) with coverage

set -e

echo "🚀 Starting comprehensive test suite..."
echo "=========================================="

# Get the script directory
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPORTS_DIR="$SCRIPT_DIR/test-reports"

# Create reports directory if it doesn't exist
mkdir -p "$REPORTS_DIR"/{backend,frontend}/{html,coverage,reports}

echo ""
echo "📦 BACKEND TESTS"
echo "================="
if [ -d "$SCRIPT_DIR/backend" ]; then
    cd "$SCRIPT_DIR/backend"
    if [ -f "run_tests_with_coverage.sh" ]; then
        chmod +x run_tests_with_coverage.sh
        ./run_tests_with_coverage.sh
    else
        echo "⚠️  Backend test script not found, running pytest directly..."
        source venv/bin/activate 2>/dev/null || true
        pytest tests/ \
            --cov=app \
            --cov-report=term-missing \
            --cov-report=html:../test-reports/backend/coverage/html \
            --cov-report=json:../test-reports/backend/coverage/coverage.json \
            --html=../test-reports/backend/html/report.html \
            --self-contained-html \
            --junit-xml=../test-reports/backend/reports/junit.xml \
            -v
    fi
else
    echo "⚠️  Backend directory not found, skipping backend tests..."
fi

echo ""
echo "📦 FRONTEND TESTS"
echo "=================="
if [ -d "$SCRIPT_DIR/frontend" ]; then
    cd "$SCRIPT_DIR/frontend"
    if [ -f "run_tests_with_coverage.sh" ]; then
        chmod +x run_tests_with_coverage.sh
        ./run_tests_with_coverage.sh
    else
        echo "⚠️  Frontend test script not found, running npm test directly..."
        npm install --save-dev @vitest/coverage-v8 2>/dev/null || true
        npm run test:coverage
    fi
else
    echo "⚠️  Frontend directory not found, skipping frontend tests..."
fi

echo ""
echo "=========================================="
echo "✅ All tests completed!"
echo ""
echo "📊 Reports generated in: $REPORTS_DIR"
echo ""
echo "Backend Reports:"
echo "  - Coverage: $REPORTS_DIR/backend/coverage/html/index.html"
echo "  - Test Report: $REPORTS_DIR/backend/html/report.html"
echo ""
echo "Frontend Reports:"
echo "  - Coverage: $REPORTS_DIR/frontend/coverage/index.html"
echo "  - Test Report: $REPORTS_DIR/frontend/test-results.html"
echo ""

