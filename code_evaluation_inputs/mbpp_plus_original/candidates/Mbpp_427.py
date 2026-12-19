from datetime import datetime

def change_date_format(dt):
    date_object = datetime.strptime(dt, "%Y-%m-%d")
    return date_object.strftime("%d-%m-%Y")

# Test the function
assert change_date_format("2026-01-02") == '02-01-2026'
