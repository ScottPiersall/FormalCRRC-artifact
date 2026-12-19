import math

def is_perfect_square(n):
    """
    Checks whether the given number is a perfect square or not.

    Args:
        n (int): The number to check.

    Returns:
        bool: True if the number is a perfect square, False otherwise.
    """
    if n < 0:
        return False  # Negative numbers cannot be perfect squares
    sqrt = math.sqrt(n)
    return sqrt == int(sqrt)

# Test cases
assert not is_perfect_square(10)
assert is_perfect_square(16)
assert is_perfect_square(25)
assert not is_perfect_square(-1)
assert not is_perfect_square(0)
assert is_perfect_square(1)
