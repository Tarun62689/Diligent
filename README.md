# 🛍️ E-Commerce Synthetic Data + SQLite Analytics

This project generates **synthetic e-commerce datasets**, loads them into a **SQLite database**, and runs an analytical SQL query across 5 tables:  
`customers`, `products`, `orders`, `order_items`, and `payments`.

It is designed for Data Engineering, SQL, ETL, and Analytics practice.

---

## 📁 Project Structure

/data
customers.csv
products.csv
orders.csv
order_items.csv
payments.csv

generate_data.py
ingest.py
report.sql
run_sql.py

yaml
Copy code

---

## ✅ Step 1 — Generate Synthetic CSV Files

Run the generator script:

```sh
python generate_data.py
This creates the following files inside /data:

customers.csv

products.csv

orders.csv

order_items.csv

payments.csv

✅ Step 2 — Ingest Data Into SQLite
Run:

sh
Copy code
python ingest.py
This creates:

Copy code
ecommerce.db
And loads all CSV data into SQLite tables.

✅ Step 3 — SQL Query Used (Core Analytics Query)
This SQL query joins customers, orders, order_items, products, and payments to create a complete order-level report.

sql
Copy code
SELECT 
  c.customer_id,
  c.name AS customer_name,
  c.email,
  o.order_id,
  o.order_date,
  p.product_id,
  p.product_name,
  oi.quantity,
  oi.price AS unit_price,
  (oi.quantity * oi.price) AS line_total,
  o.total_amount,
  pay.payment_method,
  pay.status
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
LEFT JOIN payments pay ON o.order_id = pay.order_id
ORDER BY o.order_date DESC, o.order_id DESC
LIMIT 200;
Saved in:

pgsql
Copy code
report.sql
✅ Step 4 — Run the SQL Query (Python)
To execute report.sql and display results:

sh
Copy code
python run_sql.py
This loads the SQL query, executes it on ecommerce.db, and prints a formatted table.

📤 Step 5 — Export Query Output to CSV (Optional)
python
Copy code
import sqlite3
import pandas as pd

db = "ecommerce.db"
sql = open("report.sql").read()

conn = sqlite3.connect(db)
df = pd.read_sql_query(sql, conn)
conn.close()

df.to_csv("report_output.csv", index=False)
print("Saved report_output.csv")
Run:

sh
Copy code
python save_report_csv.py
Output:

Copy code
report_output.csv
📈 Example Output
customer_name	product_name	quantity	line_total	total_amount	payment_method
Sneha Das	Board Game	3	13000.32	65174.20	UPI
Aarav Verma	Backpack	5	14972.20	25098.00	Wallet
Sameer Verma	LED Bulb	3	9320.22	38786.73	NetBanking

🧰 Tech Stack
Python — Data generation, ingestion, reporting

Pandas — CSV handling

SQLite — Lightweight analytical database

SQL — Multi-table joins and aggregation


```
Data
├─ data
│  ├─ customers.csv
│  ├─ orders.csv
│  ├─ order_items.csv
│  ├─ payments.csv
│  └─ products.csv
├─ ecommerce.db
├─ generate_data.py
├─ ingest.py
├─ report.sql
├─ report_output.csv
├─ run_sql.py
└─ save_report_csv.py


```
