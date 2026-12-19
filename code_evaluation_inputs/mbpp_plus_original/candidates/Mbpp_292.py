from math import floor

def find(n, m):
    if m == 0:
        raise ValueError("Division by zero is not allowed.")
    return floor(n / m)

# Test the function
assert find(10, 3) == 3
