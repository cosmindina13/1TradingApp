import duckdb

c = duckdb.connect('E:/1TradingApp/TradingTools/data/replaydata.duckdb', read_only=True)
print("=== Current bars_1sec_raw ===")
rows = c.execute("""
    SELECT strftime('%Y%m%d', bucket) AS d, COUNT(*) AS bars
    FROM bars_1sec_raw GROUP BY 1 ORDER BY 1
""").fetchall()
for r in rows: print(f'  {r[0]}: {r[1]:,}')
print(f'TOTAL: {c.execute("SELECT COUNT(*) FROM bars_1sec_raw").fetchone()[0]:,}')