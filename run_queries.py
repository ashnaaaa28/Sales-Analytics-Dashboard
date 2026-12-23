"""Store the cleaned data in SQLite and run every query in analysis/."""
import sqlite3
from pathlib import Path
import pandas as pd
from prep import load_data

root = Path(__file__).parent
df = load_data()
df.columns = [c.lower().replace(" ", "_").replace("-", "_") for c in df.columns]
con = sqlite3.connect(root / "sales.db")
df.to_sql("sales", con, index=False, if_exists="replace")

for block in (root / "analysis" / "sales_queries.sql").read_text().split("-- name: ")[1:]:
    name, query = block.split("\n", 1)
    print(f"\n=== {name} ===")
    print(pd.read_sql(query, con).to_string(index=False))
con.close()
