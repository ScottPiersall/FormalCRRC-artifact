from datetime import datetime

def check_monthnumber_number(monthnum3):
    if monthnum3 < 1 or monthnum3 > 12:
        return False
    else:
        if monthnum3 in [4, 6, 9, 11]:
            return False
        else:
            return True

# Test the function
assert check_monthnumber_number(6) == True
