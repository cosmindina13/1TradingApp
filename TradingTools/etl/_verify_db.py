import duckdb

c = duckdb.connect('E:/1TradingApp/TradingTools/data/replaydata.duckdb', read_only=True)

print("=== bars_1sec_raw by date ===")
rows = c.execute("""
    SELECT strftime('%Y%m%d', bucket) AS d,
           COUNT(*) AS bars,
           MIN(bucket) AS first_ts,
           MAX(bucket) AS last_ts
    FROM bars_1sec_raw
    GROUP BY 1 ORDER BY 1
""").fetchall()
for r in rows:
    print(f'  {r[0]}: {r[1]:>8,} bars  {r[2]} -> {r[3]}')

print()
total = c.execute('SELECT COUNT(*) FROM bars_1sec_raw').fetchone()[0]
print(f'TOTAL bars_1sec: {total:,}')

print()
print("=== rollups ===")
for tf in ['bars_5sec', 'bars_15sec', 'bars_1min']:
    cnt = c.execute(f'SELECT COUNT(*) FROM {tf}_raw').fetchone()[0]
    print(f'  {tf}_raw: {cnt:,}')

print()
print("=== L2 snapshots ===")
l2 = c.execute('SELECT COUNT(*) FROM l2_snapshots_1sec_raw').fetchone()[0]
print(f'  l2_snapshots_1sec_raw: {l2:,}')
l2_by_date = c.execute("""
    SELECT strftime('%Y%m%d', bucket) AS d, COUNT(*) AS n
    FROM l2_snapshots_1sec_raw GROUP BY 1 ORDER BY 1
""").fetchall()
for r in l2_by_date:
    print(f'    {r[0]}: {r[1]:,}')

# Check for gaps in the date range
print()
print("=== date coverage check ===")
all_dates = c.execute("""
    SELECT DISTINCT strftime('%Y%m%d', bucket) AS d
    FROM bars_1sec_raw
    ORDER BY 1
""").fetchall()
dates = [r[0] for r in all_dates]
print(f'Dates in DB: {len(dates)}')
print(f'Range: {dates[0]} -> {dates[-1]}')

# Check which weekdays are missing
import datetime
start = datetime.date(int(dates[0][:4]), int(dates[0][4:6]), int(dates[0][6:8]))
end = datetime.date(int(dates[-1][:4]), int(dates[-1][4:6]), int(dates[-1][6:8]))
db_set = set(dates)
missing = []
d = start
while d <= end:
    ds = d.strftime('%Y%m%d')
    if ds not in db_set:
        missing.append((ds, d.strftime('%A')))
    d += datetime.timedelta(days=1)
if missing:
    print(f'Missing dates ({len(missing)}):')
    for ds, wd in missing:
        print(f'  {ds} ({wd})')
else:
    print('No gaps in date range!')