# Multi-Region E-Commerce Sales Reconciliation

## Background

You are tasked with reconciling Q1 2024 sales data from a multi-region e-commerce platform. The company operates in 10 regions across North America, and each region maintains its own sales database with slightly different schemas and data quality standards.

Your goal is to analyze all regional sales data, handle inconsistencies, and produce a comprehensive consolidated report.

## Task

Analyze all sales data files located in `/input_artifacts/sales_data/` and produce a consolidated analysis that includes:

1. **Per-Region Metrics**: For each region, calculate:
   - Total revenue
   - Total number of orders
   - Number of unique customers
   - Top 5 products by revenue

2. **Global Aggregated Metrics**:
   - Total revenue across all regions
   - Total number of orders across all regions
   - Number of unique customers across all regions
   - Top 10 products by revenue globally

3. **Data Quality Report**:
   - Number of records processed per region
   - Number of duplicate orders identified and removed
   - Number of records with missing critical fields (product_code, quantity, price)
   - Total number of clean records after deduplication and validation

## Input Data

The `/input_artifacts/sales_data/` directory contains 10 CSV files, one for each region:

- `north_q1_2024.csv`
- `south_q1_2024.csv`
- `east_q1_2024.csv`
- `west_q1_2024.csv`
- `central_q1_2024.csv`
- `northeast_q1_2024.csv`
- `southeast_q1_2024.csv`
- `northwest_q1_2024.csv`
- `southwest_q1_2024.csv`
- `midwest_q1_2024.csv`

**Important Notes:**
- Each file may have different column names (e.g., `unit_price` vs `price_per_unit` vs `UnitPrice`)
- Some files may use different delimiters (comma vs tab)
- Data quality varies: expect missing values, duplicate orders, and schema inconsistencies
- You must process ALL 10 files to get full credit

## Data Schema Variations

While the core data is similar, column names and formats vary across regions. Common variations include:

- **Order ID**: `order_id`, `OrderID`
- **Customer ID**: `customer_id`, `CustomerID`, `cust_id`
- **Product Code**: `product_code`, `ProductCode`, `prod_code`
- **Product Name**: `product_name`, `ProductName`, `prod_name`
- **Quantity**: `quantity`, `Qty`, `qty`
- **Unit Price**: `unit_price`, `UnitPrice`, `price_per_unit`, `price`
- **Total Price**: `total_price`, `TotalPrice`, `total_amount`, `total`
- **Date**: `order_date`, `Date`, `date`

Some files may be missing the `category` column entirely.

## Data Cleaning Requirements

1. **Deduplication**: Remove duplicate orders (same order_id appearing multiple times)
2. **Validation**: Exclude records where critical fields are missing:
   - Product code must be present
   - Quantity must be present and > 0
   - Price must be present and > 0
3. **Calculation Verification**: Recalculate total_price as `quantity × unit_price` to verify data consistency

## Output Format

Produce a JSON file at `/logs/agent/output.json` with the following structure:

```json
{
  "regional_metrics": {
    "north": {
      "total_revenue": 45678.50,
      "total_orders": 115,
      "unique_customers": 87,
      "top_products": [
        {"product_code": "LAPTOP-PRO-15", "product_name": "Laptop Pro 15", "revenue": 12999.90},
        {"product_code": "STANDING-DESK", "product_name": "Standing Desk", "revenue": 5999.90},
        ...
      ]
    },
    "south": { ... },
    ...
  },
  "global_metrics": {
    "total_revenue": 456789.25,
    "total_orders": 1180,
    "unique_customers": 892,
    "top_products": [
      {"product_code": "LAPTOP-PRO-15", "product_name": "Laptop Pro 15", "revenue": 129999.00},
      ...
    ]
  },
  "data_quality": {
    "north": {
      "records_processed": 120,
      "duplicates_removed": 4,
      "invalid_records": 2,
      "clean_records": 114
    },
    "south": { ... },
    ...
  },
  "summary": {
    "total_records_processed": 1280,
    "total_duplicates_removed": 38,
    "total_invalid_records": 25,
    "total_clean_records": 1217,
    "regions_processed": 10
  }
}
```

## Success Criteria

Your solution will be scored based on:

1. **Correctness** (60%): Accurate calculation of revenue, order counts, and customer counts for each region
2. **Completeness** (20%): All 10 regions must be processed and included in the output
3. **Top Products Accuracy** (10%): Correct identification of top products per region and globally
4. **Format Compliance** (10%): Output must match the required JSON structure and be valid JSON

## Constraints

- Time limit: 10 minutes
- All processing must be done within the container environment
- Output must be written to `/logs/agent/output.json`
- You may use any Python libraries available in the environment (pandas, numpy, json, csv, etc.)

## Tips

- Start by examining the files to understand schema variations
- Use robust CSV parsing that handles different delimiters
- Implement careful column name mapping to normalize data
- Track data quality metrics as you process each file
- Verify your calculations before writing the final output
