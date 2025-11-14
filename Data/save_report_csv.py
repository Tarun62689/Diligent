import sqlite3
import pandas as pd

db = "ecommerce.db"
sql = open("report.sql").read()

conn = sqlite3.connect(db)
df = pd.read_sql_query(sql, conn)
conn.close()

output_file = "report_output.csv"
df.to_csv(output_file, index=False)

print("Saved to:", output_file)
