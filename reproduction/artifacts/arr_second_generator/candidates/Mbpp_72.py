def dif_Square(n):
    """
    Checks whether the given number can be represented as the difference of two squares or not.

    Args:
        n (int): The number to check.

    Returns:
        bool: True if the number can be represented as the difference of two squares, False otherwise.
    """
    if n < 0:
        return False  # Negative numbers cannot be represented as the difference of two squares

    i = 0
    while i * i <= n:
        if (i * i - n) >= 0 and (i * i - n) % 2 == 0:
            return True
        i += 1

    return False

# Test cases
assert dif_Square(5)
assert dif_Square(10)
assert not dif_Square(7)
assert not dif_Square(-3)
