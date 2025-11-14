import sqlite3
import pandas as pd

db = "ecommerce.db"
sql = open("report.sql").read()

conn = sqlite3.connect(db)
df = pd.read_sql_query(sql, conn)
conn.close()

print(df.head(20).to_string(index=False))
