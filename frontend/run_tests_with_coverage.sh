#!/bin/bash

# Script to run frontend tests with coverage and generate reports

set -e

echo "🔍 Running frontend tests with coverage..."

# Navigate to frontend directory
cd "$(dirname "$0")"

# Install dependencies if needed
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies..."
    npm install
fi

# Install coverage provider if needed
if ! npm list @vitest/coverage-v8 > /dev/null 2>&1; then
    echo "📦 Installing @vitest/coverage-v8..."
    npm install --save-dev @vitest/coverage-v8
fi

# Run tests with coverage
echo "🧪 Running tests..."
npm run test:coverage

# Generate HTML report
npm run test:report

echo "✅ Frontend tests completed!"
echo "📊 Coverage report: test-reports/frontend/coverage/index.html"
echo "📄 Test report: test-reports/frontend/test-results.html"

