from math import floor

def last_Digit(n):
    if n < 0:
        n *= -1
    return floor(n % 10)

# Test the function
assert last_Digit(123) == 3
