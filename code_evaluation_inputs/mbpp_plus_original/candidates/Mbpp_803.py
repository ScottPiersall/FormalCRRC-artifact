import math

def is_perfect_square(n):
    sqrt = math.sqrt(n)
    return sqrt.is_integer()

# Test case
assert not is_perfect_square(10)
