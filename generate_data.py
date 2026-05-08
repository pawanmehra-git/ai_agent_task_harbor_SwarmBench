import csv
import random
from datetime import datetime, timedelta

# Product catalog
products = [
    ("LAPTOP-PRO-15", 1299.99, "Electronics"),
    ("WIRELESS-MOUSE", 29.99, "Electronics"),
    ("USB-C-CABLE", 12.99, "Electronics"),
    ("OFFICE-CHAIR-DELUXE", 349.99, "Furniture"),
    ("STANDING-DESK", 599.99, "Furniture"),
    ("MONITOR-27", 399.99, "Electronics"),
    ("KEYBOARD-MECH", 149.99, "Electronics"),
    ("HEADPHONES-NC", 249.99, "Electronics"),
    ("WEBCAM-HD", 89.99, "Electronics"),
    ("DESK-LAMP-LED", 45.99, "Furniture"),
    ("NOTEBOOK-A5", 8.99, "Stationery"),
    ("PEN-SET-PREMIUM", 24.99, "Stationery"),
    ("BACKPACK-LAPTOP", 79.99, "Accessories"),
    ("WATER-BOTTLE", 19.99, "Accessories"),
    ("PHONE-CASE", 15.99, "Accessories"),
]

regions = ["north", "south", "east", "west", "central", "northeast", "southeast", "northwest", "southwest", "midwest"]

def generate_customer_id():
    return f"CUST{random.randint(10000, 99999)}"

def generate_order_id():
    return f"ORD{random.randint(100000, 999999)}"

def generate_date(start_date, end_date):
    delta = end_date - start_date
    random_days = random.randint(0, delta.days)
    return (start_date + timedelta(days=random_days)).strftime("%Y-%m-%d")

# Generate 10 CSV files with varying schemas
configs = [
    # Region North - Standard schema
    {
        "filename": "north_q1_2024.csv",
        "region": "north",
        "columns": ["order_id", "customer_id", "product_code", "product_name", "category", "quantity", "unit_price", "total_price", "order_date"],
        "rows": 120,
        "start_date": datetime(2024, 1, 1),
        "end_date": datetime(2024, 3, 31),
        "missing_rate": 0.02,
        "duplicate_rate": 0.03,
    },
    # Region South - Different column order, some missing values
    {
        "filename": "south_q1_2024.csv",
        "region": "south",
        "columns": ["order_date", "order_id", "customer_id", "product_code", "quantity", "unit_price", "total_price", "product_name"],
        "rows": 135,
        "start_date": datetime(2024, 1, 1),
        "end_date": datetime(2024, 3, 31),
        "missing_rate": 0.05,
        "duplicate_rate": 0.02,
    },
    # Region East - Missing category column
    {
        "filename": "east_q1_2024.csv",
        "region": "east",
        "columns": ["order_id", "customer_id", "product_code", "product_name", "quantity", "price_per_unit", "total_amount", "date"],
        "rows": 145,
        "start_date": datetime(2024, 1, 1),
        "end_date": datetime(2024, 3, 31),
        "missing_rate": 0.03,
        "duplicate_rate": 0.04,
    },
    # Region West - Different naming conventions
    {
        "filename": "west_q1_2024.csv",
        "region": "west",
        "columns": ["OrderID", "CustomerID", "ProductCode", "ProductName", "Category", "Qty", "UnitPrice", "TotalPrice", "Date"],
        "rows": 130,
        "start_date": datetime(2024, 1, 1),
        "end_date": datetime(2024, 3, 31),
        "missing_rate": 0.04,
        "duplicate_rate": 0.02,
    },
    # Region Central
    {
        "filename": "central_q1_2024.csv",
        "region": "central",
        "columns": ["order_id", "customer_id", "product_code", "product_name", "category", "quantity", "unit_price", "total_price", "order_date"],
        "rows": 125,
        "start_date": datetime(2024, 1, 1),
        "end_date": datetime(2024, 3, 31),
        "missing_rate": 0.06,
        "duplicate_rate": 0.05,
    },
    # Region Northeast - Tab separated instead of comma
    {
        "filename": "northeast_q1_2024.csv",
        "region": "northeast",
        "columns": ["order_id", "customer_id", "product_code", "product_name", "category", "quantity", "unit_price", "total_price", "order_date"],
        "rows": 110,
        "start_date": datetime(2024, 1, 1),
        "end_date": datetime(2024, 3, 31),
        "missing_rate": 0.03,
        "duplicate_rate": 0.03,
        "delimiter": "\t",
    },
    # Region Southeast
    {
        "filename": "southeast_q1_2024.csv",
        "region": "southeast",
        "columns": ["order_id", "cust_id", "prod_code", "prod_name", "category", "qty", "price", "total", "date"],
        "rows": 140,
        "start_date": datetime(2024, 1, 1),
        "end_date": datetime(2024, 3, 31),
        "missing_rate": 0.04,
        "duplicate_rate": 0.02,
    },
    # Region Northwest
    {
        "filename": "northwest_q1_2024.csv",
        "region": "northwest",
        "columns": ["order_id", "customer_id", "product_code", "product_name", "category", "quantity", "unit_price", "total_price", "order_date"],
        "rows": 115,
        "start_date": datetime(2024, 1, 1),
        "end_date": datetime(2024, 3, 31),
        "missing_rate": 0.05,
        "duplicate_rate": 0.06,
    },
    # Region Southwest
    {
        "filename": "southwest_q1_2024.csv",
        "region": "southwest",
        "columns": ["order_id", "customer_id", "product_code", "product_name", "category", "quantity", "unit_price", "total_price", "order_date"],
        "rows": 128,
        "start_date": datetime(2024, 1, 1),
        "end_date": datetime(2024, 3, 31),
        "missing_rate": 0.03,
        "duplicate_rate": 0.03,
    },
    # Region Midwest
    {
        "filename": "midwest_q1_2024.csv",
        "region": "midwest",
        "columns": ["order_id", "customer_id", "product_code", "product_name", "category", "quantity", "unit_price", "total_price", "order_date"],
        "rows": 132,
        "start_date": datetime(2024, 1, 1),
        "end_date": datetime(2024, 3, 31),
        "missing_rate": 0.04,
        "duplicate_rate": 0.03,
    },
]

for config in configs:
    filepath = f"sales-reconciliation-task/environment/input_artifacts/sales_data/{config['filename']}"
    delimiter = config.get('delimiter', ',')

    rows_data = []
    seen_orders = set()

    for i in range(config['rows']):
        product = random.choice(products)
        product_code, unit_price, category = product
        product_name = product_code.replace("-", " ").title()

        quantity = random.randint(1, 10)
        total_price = round(unit_price * quantity, 2)

        order_id = generate_order_id()
        customer_id = generate_customer_id()
        order_date = generate_date(config['start_date'], config['end_date'])

        # Create row dict with normalized keys first
        row_data = {
            "order_id": order_id,
            "customer_id": customer_id,
            "product_code": product_code,
            "product_name": product_name,
            "category": category,
            "quantity": quantity,
            "unit_price": unit_price,
            "total_price": total_price,
            "order_date": order_date,
        }

        # Add duplicates
        if random.random() < config['duplicate_rate'] and len(rows_data) > 0:
            row_data = rows_data[-1].copy()
        else:
            seen_orders.add(order_id)

        # Map to actual column names for this file
        actual_row = {}
        for col in config['columns']:
            col_lower = col.lower()

            # Map various column name variations to normalized keys
            if col_lower in ['order_id', 'orderid']:
                actual_row[col] = row_data.get('order_id', '')
            elif col_lower in ['customer_id', 'customerid', 'cust_id']:
                actual_row[col] = row_data.get('customer_id', '')
            elif col_lower in ['product_code', 'productcode', 'prod_code']:
                actual_row[col] = row_data.get('product_code', '')
            elif col_lower in ['product_name', 'productname', 'prod_name']:
                actual_row[col] = row_data.get('product_name', '')
            elif col_lower in ['category']:
                actual_row[col] = row_data.get('category', '')
            elif col_lower in ['quantity', 'qty']:
                actual_row[col] = row_data.get('quantity', '')
            elif col_lower in ['unit_price', 'unitprice', 'price_per_unit', 'price']:
                actual_row[col] = row_data.get('unit_price', '')
            elif col_lower in ['total_price', 'totalprice', 'total_amount', 'total']:
                actual_row[col] = row_data.get('total_price', '')
            elif col_lower in ['order_date', 'orderdate', 'date']:
                actual_row[col] = row_data.get('order_date', '')
            else:
                actual_row[col] = ""

        # Add missing values
        if random.random() < config['missing_rate']:
            missing_col = random.choice([c for c in config['columns'] if c.lower() not in ['order_id', 'orderid']])
            actual_row[missing_col] = ""

        rows_data.append(actual_row)

    # Write CSV
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=config['columns'], delimiter=delimiter)
        writer.writeheader()
        writer.writerows(rows_data)

    print(f"Generated {filepath} with {len(rows_data)} rows")

print("\nAll CSV files generated successfully!")
