#!/usr/bin/env python3
"""
Verifier for Multi-Region E-Commerce Sales Reconciliation Task

Scoring breakdown:
- 60%: Correctness of regional metrics (6% per region × 10 regions)
- 20%: Global metrics correctness
- 10%: Top products accuracy
- 10%: Format compliance and completeness
"""

import json
import csv
from pathlib import Path
from collections import defaultdict

def load_ground_truth():
    """Load and process all CSV files to calculate ground truth metrics"""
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

    ground_truth = {}
    global_customers = set()
    global_products = defaultdict(lambda: {"name": "", "revenue": 0.0})

    for region, filename in regions.items():
        filepath = data_dir / filename

        # Detect delimiter
        with open(filepath, 'r', encoding='utf-8') as f:
            first_line = f.readline()
            delimiter = '\t' if '\t' in first_line else ','

        # Read CSV
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f, delimiter=delimiter)
            rows = list(reader)

        # Track seen order IDs for deduplication
        seen_orders = set()
        customers = set()
        products = defaultdict(lambda: {"name": "", "revenue": 0.0})
        total_revenue = 0.0
        total_orders = 0

        records_processed = len(rows)
        duplicates_removed = 0
        invalid_records = 0

        for row in rows:
            # Normalize column names
            row_normalized = {k.lower(): v for k, v in row.items()}

            # Extract fields with various naming conventions
            order_id = row_normalized.get('order_id') or row_normalized.get('orderid') or ''
            customer_id = row_normalized.get('customer_id') or row_normalized.get('customerid') or row_normalized.get('cust_id') or ''
            product_code = row_normalized.get('product_code') or row_normalized.get('productcode') or row_normalized.get('prod_code') or ''
            product_name = row_normalized.get('product_name') or row_normalized.get('productname') or row_normalized.get('prod_name') or ''

            quantity_str = row_normalized.get('quantity') or row_normalized.get('qty') or '0'
            price_str = row_normalized.get('unit_price') or row_normalized.get('unitprice') or row_normalized.get('price_per_unit') or row_normalized.get('price') or '0'

            # Validation: skip if critical fields missing
            try:
                quantity = int(quantity_str) if quantity_str else 0
                unit_price = float(price_str) if price_str else 0.0
            except (ValueError, TypeError):
                invalid_records += 1
                continue

            if not product_code or quantity <= 0 or unit_price <= 0:
                invalid_records += 1
                continue

            # Deduplication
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
                global_customers.add(customer_id)

            # Track products
            if product_code:
                products[product_code]["name"] = product_name
                products[product_code]["revenue"] += revenue
                global_products[product_code]["name"] = product_name
                global_products[product_code]["revenue"] += revenue

        # Get top 5 products for region
        top_products = sorted(
            [{"product_code": code, "product_name": data["name"], "revenue": round(data["revenue"], 2)}
             for code, data in products.items()],
            key=lambda x: x["revenue"],
            reverse=True
        )[:5]

        clean_records = records_processed - duplicates_removed - invalid_records

        ground_truth[region] = {
            "total_revenue": round(total_revenue, 2),
            "total_orders": total_orders,
            "unique_customers": len(customers),
            "top_products": top_products,
            "data_quality": {
                "records_processed": records_processed,
                "duplicates_removed": duplicates_removed,
                "invalid_records": invalid_records,
                "clean_records": clean_records,
            }
        }

    # Calculate global metrics
    total_revenue_global = sum(r["total_revenue"] for r in ground_truth.values())
    total_orders_global = sum(r["total_orders"] for r in ground_truth.values())

    top_products_global = sorted(
        [{"product_code": code, "product_name": data["name"], "revenue": round(data["revenue"], 2)}
         for code, data in global_products.items()],
        key=lambda x: x["revenue"],
        reverse=True
    )[:10]

    ground_truth["_global"] = {
        "total_revenue": round(total_revenue_global, 2),
        "total_orders": total_orders_global,
        "unique_customers": len(global_customers),
        "top_products": top_products_global,
    }

    return ground_truth


def verify_output():
    """Verify the agent's output and assign a score"""
    output_path = Path("/logs/agent/output.json")

    if not output_path.exists():
        print("ERROR: Output file not found at /logs/agent/output.json")
        return 0.0, []

    try:
        with open(output_path, 'r') as f:
            output = json.load(f)
    except json.JSONDecodeError as e:
        print(f"ERROR: Invalid JSON in output file: {e}")
        return 0.0, []

    # Load ground truth
    print("Calculating ground truth metrics...")
    ground_truth = load_ground_truth()

    score = 0.0
    checks = []

    # Check 1: Regional metrics correctness (60% total, 6% per region)
    regional_score_per_region = 0.06
    regions = ["north", "south", "east", "west", "central", "northeast", "southeast", "northwest", "southwest", "midwest"]

    regional_metrics = output.get("regional_metrics", {})

    for region in regions:
        region_score = 0.0

        if region not in regional_metrics:
            checks.append((f"region_{region}_present", False, regional_score_per_region))
            continue

        agent_data = regional_metrics[region]
        truth_data = ground_truth[region]

        # Check revenue (tolerance: 1%)
        agent_revenue = agent_data.get("total_revenue", 0)
        truth_revenue = truth_data["total_revenue"]
        revenue_match = abs(agent_revenue - truth_revenue) / max(truth_revenue, 1) < 0.01

        # Check orders (exact match)
        agent_orders = agent_data.get("total_orders", 0)
        truth_orders = truth_data["total_orders"]
        orders_match = agent_orders == truth_orders

        # Check customers (tolerance: ±2)
        agent_customers = agent_data.get("unique_customers", 0)
        truth_customers = truth_data["unique_customers"]
        customers_match = abs(agent_customers - truth_customers) <= 2

        # Award partial credit for this region
        if revenue_match and orders_match and customers_match:
            region_score = regional_score_per_region
        elif revenue_match and orders_match:
            region_score = regional_score_per_region * 0.7
        elif revenue_match or orders_match:
            region_score = regional_score_per_region * 0.4

        score += region_score
        checks.append((f"region_{region}_metrics", region_score > 0, regional_score_per_region))

    # Check 2: Global metrics correctness (20%)
    global_metrics = output.get("global_metrics", {})
    truth_global = ground_truth["_global"]

    global_revenue_match = False
    global_orders_match = False
    global_customers_match = False

    if global_metrics:
        agent_global_revenue = global_metrics.get("total_revenue", 0)
        truth_global_revenue = truth_global["total_revenue"]
        global_revenue_match = abs(agent_global_revenue - truth_global_revenue) / max(truth_global_revenue, 1) < 0.01

        agent_global_orders = global_metrics.get("total_orders", 0)
        truth_global_orders = truth_global["total_orders"]
        global_orders_match = agent_global_orders == truth_global_orders

        agent_global_customers = global_metrics.get("unique_customers", 0)
        truth_global_customers = truth_global["unique_customers"]
        global_customers_match = abs(agent_global_customers - truth_global_customers) <= 5

    global_score = 0.0
    if global_revenue_match and global_orders_match and global_customers_match:
        global_score = 0.20
    elif global_revenue_match and global_orders_match:
        global_score = 0.14
    elif global_revenue_match or global_orders_match:
        global_score = 0.08

    score += global_score
    checks.append(("global_metrics", global_score > 0, 0.20))

    # Check 3: Top products accuracy (10%)
    top_products_score = 0.0

    if global_metrics and "top_products" in global_metrics:
        agent_top_products = global_metrics["top_products"]
        truth_top_products = truth_global["top_products"]

        # Check if top 3 products match (order doesn't matter for partial credit)
        agent_top_codes = set(p.get("product_code", "") for p in agent_top_products[:3])
        truth_top_codes = set(p.get("product_code", "") for p in truth_top_products[:3])

        overlap = len(agent_top_codes & truth_top_codes)
        top_products_score = (overlap / 3.0) * 0.10

    score += top_products_score
    checks.append(("top_products_accuracy", top_products_score > 0, 0.10))

    # Check 4: Format compliance (10%)
    format_score = 0.0

    has_regional_metrics = "regional_metrics" in output
    has_global_metrics = "global_metrics" in output
    has_data_quality = "data_quality" in output
    has_summary = "summary" in output

    format_checks = [has_regional_metrics, has_global_metrics, has_data_quality, has_summary]
    format_score = (sum(format_checks) / 4.0) * 0.10

    score += format_score
    checks.append(("format_compliance", format_score > 0, 0.10))

    return score, checks


def main():
    score, checks = verify_output()

    # Create verifier output directory
    Path("/logs/verifier").mkdir(parents=True, exist_ok=True)

    # Write reward
    with open("/logs/verifier/reward.txt", "w") as f:
        f.write(str(round(score, 4)))

    # Print results
    print("\n" + "="*60)
    print("VERIFICATION RESULTS")
    print("="*60)

    for check_name, passed, weight in checks:
        status = "PASS" if passed else "FAIL"
        print(f"{check_name:.<50} {status} ({weight:.2f})")

    print("="*60)
    print(f"FINAL SCORE: {score:.4f}")
    print("="*60)

    return 0 if score > 0 else 1


if __name__ == "__main__":
    exit(main())
