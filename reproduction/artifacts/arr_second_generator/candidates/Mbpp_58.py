def opposite_Signs(x, y):
    """
    This function checks whether two integers have opposite signs or not.

    Args:
        x (int): The first integer.
        y (int): The second integer.

    Returns:
        bool: True if the integers have opposite signs, False otherwise.
    """
    # Use the fact that the product of two numbers with opposite signs is negative
    return (x * y) < 0

# Test the function
assert opposite_Signs(1, -2)
assert opposite_Signs(-3, 4)
assert not opposite_Signs(5, 6)
assert not opposite_Signs(-7, -8)
