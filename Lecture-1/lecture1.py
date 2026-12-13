import duckdb

con = duckdb.connect("lesson1.db")

# Source: 1 million bookings
con.execute("""
CREATE OR REPLACE TABLE raw_bookings AS
SELECT i AS booking_id,
       ['DXB','LHR','BOM','JFK'][1 + i % 4] AS origin,
       100 + (i % 900) AS fare,
       DATE '2026-01-01' + CAST(i % 300 AS INTEGER) AS booked_on
FROM range(1000000) t(i)
""")

# Simulate a retry that re-delivers 1,000 rows
con.execute("""
INSERT INTO raw_bookings
SELECT * FROM raw_bookings WHERE booking_id < 1000
""")

# Transform
con.execute("""
CREATE OR REPLACE TABLE daily_revenue AS
SELECT booked_on, origin, SUM(fare) AS revenue, COUNT(*) AS bookings
FROM (SELECT DISTINCT * FROM raw_bookings)
GROUP BY ALL
""")



con.execute("""
INSERT INTO raw_bookings VALUES (42, 'LHR', 450, DATE '2026-01-01')
""")

print(con.sql("SELECT SUM(bookings), SUM(revenue) FROM daily_revenue"))