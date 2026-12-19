from functools import reduce

def sum_series(n):
    if n <= 0:
        raise ValueError("n must be a positive integer")

    return sum(range(n, 0, -2))

# Test the function
assert sum_series(6) == 12
