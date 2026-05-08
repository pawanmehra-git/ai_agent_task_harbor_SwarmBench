# Gap Strategy

## Why Single-Agent Should Struggle

**Number of artifacts:** 10 CSV files with 1,280 total records

**Estimated input size:** ~180,000 tokens
- Each CSV file: ~120-145 rows × 9-10 columns = ~15,000-18,000 tokens per file
- Combined raw data + task context + intermediate reasoning

**Coverage pressure:**
- A single agent must sequentially process all 10 files
- High risk of losing track of which files have been processed
- Expected failure: missing 2-3 files entirely, resulting in incomplete regional_metrics
- Context window degradation after processing 5-6 files leads to errors in later files

**Schema confusion:**
- 6 different schema variations with different column names
- Must maintain mental mapping of: `unit_price` vs `UnitPrice` vs `price_per_unit` vs `price`
- Northeast file uses TAB delimiter (easy to miss without careful inspection)
- Expected failure: mixing column mappings between regions, reading wrong columns

**Reconciliation pressure:**
- Must track hundreds of unique product codes across all regions
- Must maintain separate customer ID sets per region, then deduplicate globally
- Must aggregate product revenues across regions to find global top 10
- Expected failure: incorrect global customer counts (double-counting), wrong top products

**Aggregation complexity:**
- Must calculate and verify:
  - 10 regional revenue totals
  - 10 regional order counts
  - 10 regional unique customer counts
  - 10 × top 5 products per region = 50 product rankings
  - Global metrics aggregated from all regions
  - Global top 10 products (requiring re-ranking)
- Expected failure: arithmetic errors in aggregation, inconsistent totals

**Expected single-agent failure mode:**
1. Processes first 5-6 files successfully
2. Loses context/attention around file 7-8
3. Misses 2-3 files entirely (coverage gap)
4. Confuses schema for remaining files (wrong columns)
5. Produces incomplete regional_metrics (7/10 regions instead of 10/10)
6. Global metrics are wrong due to missing regions
7. Score: ~0.42-0.54 (missing 3 regions = -18%, schema errors = -8-12%, aggregation errors = -6-10%)

## Why Multi-Agent Should Succeed

**Natural subproblems:** 10 independent CSV files = 10 independent map tasks + 1 reduce task

**Sub-agent ownership plan:**
- Each map agent processes exactly 1 CSV file
- Agent receives specific schema hints for its region (e.g., "Northeast uses TAB delimiter", "West uses PascalCase")
- Agent produces standardized JSON output: `{region, total_revenue, total_orders, unique_customers, top_products, data_quality}`
- No schema confusion: each agent only sees 1 schema variation
- No coverage pressure: each agent has 1 clear file assignment

**Reducer strategy:**
- Reduce agent reads 10 JSON outputs from map agents
- Verifies all 10 regions present (completeness check)
- Aggregates revenue/orders by simple summation
- Aggregates customer IDs (already deduplicated within regions)
- Merges product data and re-ranks for global top 10
- Produces final output in required format

**Why final synthesis is verifiable:**
- Reducer can explicitly check: `len(regional_outputs) == 10`
- If any region missing, reducer can report error before synthesis
- Each regional output has standardized schema, easy to parse
- Simple aggregation operations with clear correctness criteria

**Parallel execution advantage:**
- 10 map agents run concurrently → completes in ~90-120 seconds
- Single agent sequential processing → 10 × 60-90 seconds = 10-15 minutes (timeout risk)
- Multi-agent stays well within 600-second timeout

## Expected Score Pattern

**Oracle expected score:** 1.0
- Processes all 10 files correctly
- Handles all schema variations
- Accurate deduplication and validation
- Correct regional and global metrics
- Proper format compliance

**Single-agent expected score:** 0.42 - 0.54
- Processes 6-7 regions successfully (~36-42% on regional metrics)
- Misses 3-4 regions entirely
- Schema confusion on 1-2 files
- Global metrics wrong due to incomplete data (~4-8% on global metrics)
- Partial top products credit (~3-5%)
- Format compliance (~7-8%)

**Multi-agent expected score:** 0.92 - 0.98
- All 10 regions processed (full 60% on regional metrics)
- Minor rounding differences possible (~2-6% loss)
- Global metrics correct (~18-20%)
- Top products mostly correct (~8-10%)
- Full format compliance (~10%)

**Target gap:** 40-50 percentage points

## Oracle Validation

- Oracle run completed: _(to be filled after running oracle)_
- Oracle reward: _(to be filled after running oracle)_
- Notes: _(any observations from oracle run)_

## Structural Gap Drivers

This task creates a fair multi-agent advantage through:

1. **Decomposability:** 10 truly independent subproblems (files don't reference each other)
2. **Context overload:** 180K tokens total vs ~18K tokens per map agent
3. **Attention degradation:** Single agent loses accuracy after processing 5-6 files
4. **Coverage verification:** Reducer can verify completeness (10 regions) before synthesis
5. **Parallel speedup:** 10× faster execution reduces timeout risk
6. **Schema isolation:** Each map agent sees only 1 schema variation vs single agent seeing 6+

This is not a trick task. The single agent has all the information needed to succeed, but the cognitive load and context management challenges create structural pressure that multi-agent coordination relieves.
