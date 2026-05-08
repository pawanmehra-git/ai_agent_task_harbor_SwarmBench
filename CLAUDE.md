# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a take-home assessment project for the Harbor Multi-Agent Swarm Benchmark. The assessment details are in `[Harbor] Multi-Agent Swarm Benchmark - 2 hrs Assessment.pdf`.

## Development Environment

### Python Virtual Environment

This project uses a Python virtual environment located in `myenv/`.

**Activate the virtual environment:**
```bash
# On Windows
./myenv/Scripts/activate

# On macOS/Linux
source myenv/bin/activate
```

**Install dependencies:**
```bash
pip install -r requirements.txt
```

**Add new dependencies:**
```bash
pip install <package-name>
pip freeze > requirements.txt
```

### Running Code

**Run Python scripts:**
```bash
python <script-name>.py
```

**Run tests (once test framework is added):**
```bash
pytest                    # Run all tests
pytest tests/test_*.py   # Run specific test file
pytest -v                # Verbose output
pytest -k "test_name"    # Run specific test by name
```

## Project Structure

### SwarmBench Task: Multi-Region E-Commerce Sales Reconciliation

The main deliverable is located in `sales-reconciliation-task/` directory:

```
sales-reconciliation-task/
├── instruction.md              # Task description for agents
├── task.toml                   # Task metadata and configuration
├── decomposition.yaml          # Multi-agent work decomposition (10 map + 1 reduce)
├── gap_strategy.md             # Explanation of expected single vs multi-agent performance gap
├── environment/
│   ├── Dockerfile             # Python 3.11 + pandas + numpy
│   └── input_artifacts/
│       └── sales_data/        # 10 CSV files with Q1 2024 sales data
├── tests/
│   ├── test.sh                # Test runner script
│   └── verify.py              # Executable verifier with partial scoring
└── solution/
    ├── solve.sh               # Oracle solution runner
    └── oracle_solution.py     # Python oracle implementation
```

### Task Overview

**Domain:** Data Analysis

**Coordination Pattern:** Map-Reduce (10 map agents + 1 reduce agent)

**Challenge:** Process 10 regional sales CSV files with varying schemas, missing values, and duplicates. Calculate per-region and global metrics including revenue, order counts, unique customers, and top products.

**Why Multi-Agent Wins:**
- Single agent faces context overload (180K tokens), schema confusion (6 variations), coverage gaps (likely misses 2-3 files)
- Multi-agent: each map agent processes 1 file independently, reducer verifies completeness and synthesizes
- Expected gap: 40-50 percentage points

## Harbor Validation

### Prerequisites

1. **Install Harbor:**
   ```bash
   git clone https://github.com/harbor-framework/harbor.git
   cd harbor
   ```

2. **Start Docker** (required for Harbor to build and run task containers)

### Run Oracle Validation

To validate that the task package is correctly configured and the oracle scores 1.0:

```bash
# From the harbor directory
uv run harbor run \
  -p /path/to/sales-reconciliation-task \
  -a oracle \
  -k 1 \
  -n 1 \
  --job-name "oracle" \
  --jobs-dir /path/to/sales-reconciliation-task/execution_logs \
  --quiet
```

**Expected result:** `reward = 1.0`

### Creating Submission Package

To create the ZIP file for submission:

```bash
cd sales-reconciliation-task
zip -r ../sales-reconciliation-task.zip . -x "*/execution_logs/*" -x "*/__pycache__/*" -x "*.pyc"
```

The ZIP should contain:
- ✅ instruction.md
- ✅ task.toml
- ✅ decomposition.yaml
- ✅ gap_strategy.md
- ✅ environment/Dockerfile
- ✅ environment/input_artifacts/sales_data/*.csv
- ✅ tests/test.sh
- ✅ tests/verify.py
- ✅ solution/solve.sh
- ✅ solution/oracle_solution.py

**Do NOT include:**
- ❌ execution_logs/
- ❌ __pycache__/
- ❌ *.pyc files

## Development Commands

### Generate Test Data

To regenerate the CSV files with different data:

```bash
python generate_data.py
```

This creates 10 CSV files in `sales-reconciliation-task/environment/input_artifacts/sales_data/` with:
- Varying schemas (different column names, delimiters)
- Realistic e-commerce data (products, customers, orders)
- Intentional data quality issues (duplicates, missing values)

### Testing the Verifier Locally

You can test the verifier logic without Harbor:

```bash
# Activate virtual environment
./myenv/Scripts/activate

# Run oracle solution to generate expected output
cd sales-reconciliation-task
python solution/oracle_solution.py

# Run verifier
python tests/verify.py
```

### Inspecting Generated Data

View a sample CSV file:

```bash
head -20 sales-reconciliation-task/environment/input_artifacts/sales_data/north_q1_2024.csv
```

Count rows per file:

```bash
wc -l sales-reconciliation-task/environment/input_artifacts/sales_data/*.csv
```
