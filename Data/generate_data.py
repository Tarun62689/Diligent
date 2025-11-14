# generate_data.py
import csv
import random
import datetime
from pathlib import Path
import pandas as pd

# -- Config --
OUT_DIR = Path("data")
OUT_DIR.mkdir(exist_ok=True)

random.seed(42)  # reproducible data

# -- helper lists --
first_names = ["Aarav","Vivaan","Aditya","Arjun","Ishaan","Kavya","Diya","Ananya","Rohan","Priya",
               "Neha","Kiran","Sonal","Rahul","Sneha","Vivek","Pooja","Sameer","Maya","Aisha"]
last_names  = ["Sharma","Verma","Patel","Singh","Gupta","Mehta","Kapoor","Kumar","Reddy","Nair",
               "Das","Khan","Joshi","Bose","Iyer"]
cities = ["Mumbai","Delhi","Bengaluru","Chennai","Hyderabad","Pune","Kolkata","Surat","Jaipur","Lucknow"]

categories = ["Electronics","Clothing","Home & Kitchen","Beauty","Sports","Books","Toys"]
products_list = [
 "Wireless Headphones","Smartphone Case","Running Shoes","Blender","Lipstick","Yoga Mat","Cookbook","Action Figure",
 "Bluetooth Speaker","Laptop Sleeve","T-shirt","Ceramic Mug","Facial Cleanser","Dumbbells","Notebook","Board Game",
 "Smartwatch","Socks Pack","Air Fryer","Shampoo","Water Bottle","Desk Lamp","Sunglasses","Jeans","Gaming Mouse",
 "Backpack","Travel Pillow","Coffee Beans","LED Bulb","Wireless Charger"
]

# -----------------------
# 1) customers.csv (50 rows)
# -----------------------
customers = []
for cid in range(1, 51):
    fn = random.choice(first_names)
    ln = random.choice(last_names)
    name = f"{fn} {ln}"
    email = f"{fn.lower()}.{ln.lower()}{cid}@example.com"
    phone = f"+91{random.randint(6000000000,9999999999)}"
    city = random.choice(cities)
    created_at = (datetime.datetime.now() - datetime.timedelta(days=random.randint(1, 1000))).strftime("%Y-%m-%d")
    customers.append({
        "customer_id": cid,
        "name": name,
        "email": email,
        "phone": phone,
        "city": city,
        "created_at": created_at
    })

pd.DataFrame(customers).to_csv(OUT_DIR/"customers.csv", index=False)

# -----------------------
# 2) products.csv (30 rows)
# -----------------------
products = []
for pid in range(1, 31):
    pname = products_list[pid-1]
    cat = random.choice(categories)
    price = round(random.uniform(199, 9999), 2)
    stock_qty = random.randint(0, 200)
    products.append({
        "product_id": pid,
        "product_name": pname,
        "category": cat,
        "price": price,
        "stock_qty": stock_qty
    })

products_df = pd.DataFrame(products)
products_df.to_csv(OUT_DIR/"products.csv", index=False)

# -----------------------
# 3) orders.csv (80 rows, total_amount placeholder)
# -----------------------
orders = []
for oid in range(1, 81):
    customer_id = random.randint(1, 50)
    order_date = (datetime.datetime.now() - datetime.timedelta(days=random.randint(0, 365))).strftime("%Y-%m-%d")
    orders.append({
        "order_id": oid,
        "customer_id": customer_id,
        "order_date": order_date,
        "total_amount": 0.0  # placeholder; will be replaced
    })

orders_df = pd.DataFrame(orders)
orders_df.to_csv(OUT_DIR/"orders.csv", index=False)

# -----------------------
# 4) order_items.csv (200 rows)
# Use product price from products.csv to keep consistency
# -----------------------
order_items = []
order_item_id = 1
for _ in range(200):
    order_id = random.randint(1, 80)
    product_row = products_df.sample(1).iloc[0]
    product_id = int(product_row["product_id"])
    price = float(product_row["price"])
    quantity = random.randint(1, 5)
    order_items.append({
        "order_item_id": order_item_id,
        "order_id": order_id,
        "product_id": product_id,
        "quantity": quantity,
        "price": price
    })
    order_item_id += 1

order_items_df = pd.DataFrame(order_items)
order_items_df.to_csv(OUT_DIR/"order_items.csv", index=False)

# -----------------------
# 5) Compute totals correctly and update orders.csv (robust to column name conflicts)
# -----------------------
order_items_df["line_total"] = order_items_df["quantity"] * order_items_df["price"]
totals = order_items_df.groupby("order_id", as_index=False)["line_total"].sum()
totals = totals.rename(columns={"line_total": "total_amount"})

# Read the orders file (the one we wrote earlier)
orders_df = pd.read_csv(OUT_DIR/"orders.csv")

# Merge using suffixes so we control resulting column names.
# If orders_df already had total_amount, it will become total_amount_old.
merged = pd.merge(orders_df, totals, on="order_id", how="left", suffixes=("_old", ""))

# After the merge, ensure there is a single 'total_amount' column:
if "total_amount" in merged.columns:
    merged["total_amount"] = merged["total_amount"].fillna(0).round(2)
elif "total_amount_old" in merged.columns and "total_amount" in merged.columns:
    # unlikely because of above, but keep safe logic
    merged["total_amount"] = merged["total_amount"].fillna(merged["total_amount_old"]).fillna(0).round(2)
elif "total_amount_old" in merged.columns and "total_amount" not in merged.columns:
    # totals may not exist (no order items for any order) — use old placeholder
    merged = merged.rename(columns={"total_amount_old": "total_amount"})
    merged["total_amount"] = merged["total_amount"].fillna(0).round(2)
else:
    # fallback: compute from order_items directly
    fallback = order_items_df.groupby("order_id", as_index=False).apply(lambda g: (g["quantity"]*g["price"]).sum()).reset_index(drop=True)
    if not fallback.empty:
        fallback.columns = ["order_id","total_amount"]
        merged = pd.merge(orders_df.drop(columns=[c for c in orders_df.columns if c=="total_amount"], errors="ignore"), fallback, on="order_id", how="left")
        merged["total_amount"] = merged["total_amount"].fillna(0).round(2)
    else:
        # nothing to sum — set zeros
        merged["total_amount"] = 0.0

# Drop any leftover old columns if present
if "total_amount_old" in merged.columns:
    merged = merged.drop(columns=["total_amount_old"])

# Save updated orders.csv
merged.to_csv(OUT_DIR/"orders.csv", index=False)

# -----------------------
# 6) payments.csv (one payment per order)
# -----------------------
payment_methods = ["Credit Card", "Debit Card", "UPI", "NetBanking", "Wallet"]
statuses = ["Paid", "Pending", "Failed"]
payments = []
pay_id = 1
for _, row in merged.iterrows():
    order_id = int(row["order_id"])
    amount = float(row["total_amount"])
    method = random.choice(payment_methods)
    # small chance of unpaid or failed
    if amount > 0 and random.random() > 0.05:
        status = "Paid"
        paid_at = row["order_date"]
    else:
        status = random.choice(statuses)
        paid_at = "" if status != "Paid" else row["order_date"]
    payments.append({
        "payment_id": pay_id,
        "order_id": order_id,
        "payment_method": method,
        "amount": amount,
        "status": status,
        "paid_at": paid_at
    })
    pay_id += 1

pd.DataFrame(payments).to_csv(OUT_DIR/"payments.csv", index=False)

# -----------------------
# Done - print summary
# -----------------------
print("Generated CSV files in:", OUT_DIR.resolve())
print("Files:")
for p in sorted(OUT_DIR.iterdir()):
    print(" -", p.name)

# Quick sample preview
try:
    print("\nSample customers (5):")
    print(pd.read_csv(OUT_DIR/"customers.csv").head())
    print("\nSample orders (5):")
    print(pd.read_csv(OUT_DIR/"orders.csv").head())
except Exception:
    pass
