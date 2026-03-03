from datetime import datetime, timezone

# This list acts as our "database table" — each item is a dictionary
# representing one analysis result.
analyses_db = []

# Auto-incrementing ID counter (simulates a database primary key)
next_id = 1
