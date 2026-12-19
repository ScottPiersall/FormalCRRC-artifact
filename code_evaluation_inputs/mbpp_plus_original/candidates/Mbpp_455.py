from datetime import datetime

def check_monthnumb_number(monthnum2):
    if monthnum2 < 1 or monthnum2 > 12:
        return False

    month = datetime(year=2022, month=monthnum2, day=32)
    return month.day != 32

# Test the function
assert check_monthnumb_number(5) == True
