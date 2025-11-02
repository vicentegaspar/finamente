#!/bin/bash

# Script to run backend tests with coverage and generate reports

set -e

echo "🔍 Running backend tests with coverage..."

# Navigate to backend directory
cd "$(dirname "$0")"

# Install dependencies if needed
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate

# Install/upgrade dependencies
echo "📦 Installing/updating dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# Set test environment variables
export DATABASE_URL="sqlite:///:memory:"
export SECRET_KEY="test-secret-key-for-testing-only"
export ALGORITHM="HS256"
export ACCESS_TOKEN_EXPIRE_MINUTES="30"

# Run tests with coverage
echo "🧪 Running tests..."
pytest tests/ \
    --cov=app \
    --cov-report=term-missing \
    --cov-report=html:../test-reports/backend/coverage/html \
    --cov-report=json:../test-reports/backend/coverage/coverage.json \
    --html=../test-reports/backend/html/report.html \
    --self-contained-html \
    --junit-xml=../test-reports/backend/reports/junit.xml \
    -v

echo "✅ Backend tests completed!"
echo "📊 Coverage report: test-reports/backend/coverage/html/index.html"
echo "📄 Test report: test-reports/backend/html/report.html"

