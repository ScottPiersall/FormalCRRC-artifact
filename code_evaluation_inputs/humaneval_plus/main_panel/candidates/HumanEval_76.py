import math

def is_simple_power(x, n):
    """Returns True if x is a simple power of n, False otherwise."""
    if x < n or n <= 1:
        return False

    root = math.isqrt(x)  # Calculate the square root of x
    return (root ** n == x) and (root + 1 > n)  # Check if the root is a simple power and greater than n
