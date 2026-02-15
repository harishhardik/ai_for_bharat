#!/bin/bash
# Quick test script

echo "Running AI Learning Assistant Tests..."
echo "======================================"
echo ""

# Activate virtual environment
source venv/bin/activate

# Run tests with coverage
pytest --cov=backend --cov-report=term-missing
