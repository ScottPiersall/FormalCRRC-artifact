import re

def is_decimal(num):
    if re.match(r'^-?\d+(\.\d{1,2})?$', num):
        return True
    else:
        return False

# Test the function
assert is_decimal('123.11') == True
assert is_decimal('123') == True
assert is_decimal('123.112') == False
assert is_decimal('abc') == False
