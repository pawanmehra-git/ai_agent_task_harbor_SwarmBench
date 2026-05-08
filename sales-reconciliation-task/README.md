# Multi-Region E-Commerce Sales Reconciliation

A SwarmBench task designed to evaluate multi-agent AI systems on data analysis with schema variations, data quality issues, and complex aggregations.

## Task Summary

**Domain:** Data Analysis  
**Coordination Pattern:** Map-Reduce  
**Estimated Sub-Agents:** 11 (10 map + 1 reduce)  
**Verifier Type:** Executable  
**Human Solving Time:** ~6 hours  

### Challenge

Process Q1 2024 sales data from 10 regional e-commerce databases with:
- **Schema variations:** 6 different column naming conventions, different delimiters
- **Data quality issues:** Missing values, duplicate orders, invalid records
- **Scale:** 1,280+ total records across 10 CSV files
- **Complex outputs:** Per-region metrics, global aggregations, top product rankings, data quality reports

### Why This Tests Multi-Agent Coordination

**Single-Agent Failure Modes:**
- Context overload: 180K tokens across all files
- Attention degradation: loses accuracy after processing 5-6 files
- Coverage gaps: likely misses 2-3 files entirely
- Schema confusion: mixes column mappings across regions
- Aggregation errors: incorrect global customer counts, wrong top products

**Multi-Agent Success Path:**
- 10 parallel map agents, each processes exactly 1 CSV file
- Clear schema guidance per agent (no confusion)
- Reducer verifies all 10 regions processed (completeness check)
- Simple aggregation with standardized inputs
- Parallel execution within timeout

**Expected Gap:** 40-50 percentage points (single: 0.42-0.54, multi: 0.92-0.98)

## File Structure

```
sales-reconciliation-task/
├── instruction.md              # Role-neutral task description
├── task.toml                   # Task metadata and configuration
├── decomposition.yaml          # Multi-agent work decomposition
├── gap_strategy.md             # Expected performance gap analysis
├── environment/
│   ├── Dockerfile             # Python 3.11 + pandas + numpy
│   └── input_artifacts/
│       └── sales_data/        # 10 CSV files (1,280 records total)
├── tests/
│   ├── test.sh                # Test runner
│   └── verify.py              # Executable verifier with partial scoring
└── solution/
    ├── solve.sh               # Oracle runner
    └── oracle_solution.py     # Oracle implementation
```

## Data Files

10 CSV files with varying schemas:

1. **north_q1_2024.csv** - Standard schema, comma-delimited
2. **south_q1_2024.csv** - Different column order, higher missing values
3. **east_q1_2024.csv** - Missing category column, different field names
4. **west_q1_2024.csv** - PascalCase column names
5. **central_q1_2024.csv** - High duplicate and missing value rates
6. **northeast_q1_2024.csv** - TAB-delimited instead of comma
7. **southeast_q1_2024.csv** - Abbreviated column names
8. **northwest_q1_2024.csv** - Very high duplicate rate
9. **southwest_q1_2024.csv** - Standard schema
10. **midwest_q1_2024.csv** - Standard schema

## Scoring Breakdown

- **60%:** Regional metrics correctness (6% per region × 10)
- **20%:** Global metrics correctness
- **10%:** Top products accuracy
- **10%:** Format compliance

**Partial credit:** Available for incomplete solutions (e.g., 7/10 regions = 42%)

## Running the Oracle

### Prerequisites

1. Install Harbor:
   ```bash
   git clone https://github.com/harbor-framework/harbor.git
   cd harbor
   ```

2. Start Docker

### Validate Oracle Scores 1.0

```bash
uv run harbor run \
  -p /absolute/path/to/sales-reconciliation-task \
  -a oracle \
  -k 1 \
  -n 1 \
  --job-name "oracle" \
  --jobs-dir /absolute/path/to/sales-reconciliation-task/execution_logs \
  --quiet
```

**Expected output:** `reward = 1.0`

## Design Rationale

This task creates a fair multi-agent advantage through:

1. **True decomposability:** 10 independent CSV files with no cross-references
2. **Context pressure:** 180K tokens total vs ~18K per map agent
3. **Schema isolation:** Each map agent sees only 1 schema variation
4. **Verifiable completeness:** Reducer can check all 10 regions processed
5. **Parallel speedup:** 10× faster execution reduces timeout risk

This is **not a trick task**. A single agent has all necessary information to succeed, but faces structural challenges that multi-agent coordination naturally solves.

## Author Notes

- **No API keys required:** Pure data processing task
- **No external dependencies:** Only pandas + numpy
- **Deterministic verification:** Executable verifier, no LLM judge needed
- **Production-ready:** Based on real-world e-commerce data reconciliation patterns
