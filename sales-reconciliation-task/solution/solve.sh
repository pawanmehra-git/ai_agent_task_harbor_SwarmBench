#!/bin/bash
set -e

echo "Running oracle solution for sales reconciliation..."

# Create output directory
mkdir -p /logs/agent

# Run the Python oracle solution
python3 /solution/oracle_solution.py

echo "Oracle solution completed successfully."
