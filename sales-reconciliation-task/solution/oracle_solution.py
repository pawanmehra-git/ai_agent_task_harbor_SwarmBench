#!/usr/bin/env python3
"""
Oracle solution for Multi-Region E-Commerce Sales Reconciliation
This solution correctly processes all 10 CSV files and produces the expected output.
"""

import json
import csv
from pathlib import Path
from collections import defaultdict


def process_csv_file(filepath, region):
    """Process a single CSV file and return regional metrics"""

    # Detect delimiter
    with open(filepath, 'r', encoding='utf-8') as f:
        first_line = f.readline()
        delimiter = '\t' if '\t' in first_line else ','

    # Read CSV
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter=delimiter)
        rows = list(reader)

    # Track metrics
    seen_orders = set()
    customers = set()
    products = defaultdict(lambda: {"name": "", "revenue": 0.0})
    total_revenue = 0.0
    total_orders = 0

    records_processed = len(rows)
    duplicates_removed = 0
    invalid_records = 0

    for row in rows:
        # Normalize column names to lowercase
        row_normalized = {k.lower(): v for k, v in row.items()}

        # Extract fields with various naming conventions
        order_id = row_normalized.get('order_id') or row_normalized.get('orderid') or ''
        customer_id = row_normalized.get('customer_id') or row_normalized.get('customerid') or row_normalized.get('cust_id') or ''
        product_code = row_normalized.get('product_code') or row_normalized.get('productcode') or row_normalized.get('prod_code') or ''
        product_name = row_normalized.get('product_name') or row_normalized.get('productname') or row_normalized.get('prod_name') or ''

        quantity_str = row_normalized.get('quantity') or row_normalized.get('qty') or '0'
        price_str = row_normalized.get('unit_price') or row_normalized.get('unitprice') or row_normalized.get('price_per_unit') or row_normalized.get('price') or '0'

        # Validation: skip if critical fields missing or invalid
        try:
            quantity = int(quantity_str) if quantity_str else 0
            unit_price = float(price_str) if price_str else 0.0
        except (ValueError, TypeError):
            invalid_records += 1
            continue

        if not product_code or quantity <= 0 or unit_price <= 0:
            invalid_records += 1
            continue

        # Deduplication: skip if we've seen this order_id
        if order_id in seen_orders:
            duplicates_removed += 1
            continue

        seen_orders.add(order_id)

        # Calculate revenue
        revenue = quantity * unit_price
        total_revenue += revenue
        total_orders += 1

        # Track customers
        if customer_id:
            customers.add(customer_id)

        # Track products
        if product_code:
            products[product_code]["name"] = product_name
            products[product_code]["revenue"] += revenue

    # Get top 5 products for this region
    top_products = sorted(
        [{"product_code": code, "product_name": data["name"], "revenue": round(data["revenue"], 2)}
         for code, data in products.items()],
        key=lambda x: x["revenue"],
        reverse=True
    )[:5]

    clean_records = records_processed - duplicates_removed - invalid_records

    return {
        "total_revenue": round(total_revenue, 2),
        "total_orders": total_orders,
        "unique_customers": len(customers),
        "top_products": top_products,
    }, {
        "records_processed": records_processed,
        "duplicates_removed": duplicates_removed,
        "invalid_records": invalid_records,
        "clean_records": clean_records,
    }, customers, products


def main():
    data_dir = Path("/input_artifacts/sales_data")

    regions = {
        "north": "north_q1_2024.csv",
        "south": "south_q1_2024.csv",
        "east": "east_q1_2024.csv",
        "west": "west_q1_2024.csv",
        "central": "central_q1_2024.csv",
        "northeast": "northeast_q1_2024.csv",
        "southeast": "southeast_q1_2024.csv",
        "northwest": "northwest_q1_2024.csv",
        "southwest": "southwest_q1_2024.csv",
        "midwest": "midwest_q1_2024.csv",
    }

    regional_metrics = {}
    data_quality = {}
    all_customers = set()
    all_products = defaultdict(lambda: {"name": "", "revenue": 0.0})

    # Process each region
    for region, filename in regions.items():
        filepath = data_dir / filename
        print(f"Processing {region}...")

        metrics, quality, customers, products = process_csv_file(filepath, region)

        regional_metrics[region] = metrics
        data_quality[region] = quality

        # Aggregate for global metrics
        all_customers.update(customers)
        for product_code, data in products.items():
            all_products[product_code]["name"] = data["name"]
            all_products[product_code]["revenue"] += data["revenue"]

    # Calculate global metrics
    total_revenue_global = sum(m["total_revenue"] for m in regional_metrics.values())
    total_orders_global = sum(m["total_orders"] for m in regional_metrics.values())

    top_products_global = sorted(
        [{"product_code": code, "product_name": data["name"], "revenue": round(data["revenue"], 2)}
         for code, data in all_products.items()],
        key=lambda x: x["revenue"],
        reverse=True
    )[:10]

    # Calculate summary
    total_records_processed = sum(q["records_processed"] for q in data_quality.values())
    total_duplicates_removed = sum(q["duplicates_removed"] for q in data_quality.values())
    total_invalid_records = sum(q["invalid_records"] for q in data_quality.values())
    total_clean_records = sum(q["clean_records"] for q in data_quality.values())

    # Build final output
    output = {
        "regional_metrics": regional_metrics,
        "global_metrics": {
            "total_revenue": round(total_revenue_global, 2),
            "total_orders": total_orders_global,
            "unique_customers": len(all_customers),
            "top_products": top_products_global,
        },
        "data_quality": data_quality,
        "summary": {
            "total_records_processed": total_records_processed,
            "total_duplicates_removed": total_duplicates_removed,
            "total_invalid_records": total_invalid_records,
            "total_clean_records": total_clean_records,
            "regions_processed": len(regions),
        }
    }

    # Write output
    output_path = Path("/logs/agent/output.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w') as f:
        json.dump(output, f, indent=2)

    print(f"\nOracle solution completed!")
    print(f"Processed {len(regions)} regions")
    print(f"Total revenue: ${output['global_metrics']['total_revenue']:,.2f}")
    print(f"Total orders: {output['global_metrics']['total_orders']}")
    print(f"Unique customers: {output['global_metrics']['unique_customers']}")
    print(f"Output written to {output_path}")


if __name__ == "__main__":
    main()
