from functools import reduce

def is_undulating(n):
    return all(digit == n % 10 for digit in str(n))

# Test case
assert is_undulating(1212121) == True
