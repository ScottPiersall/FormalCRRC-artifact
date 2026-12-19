def hexagonal_num(n):
    """
    Calculate the nth hexagonal number.

    The nth hexagonal number is the number of hexagons in an equilateral triangle
    with n rows. It can be calculated using the formula: n * (2n - 1).

    Args:
        n (int): The position of the hexagonal number.

    Returns:
        int: The nth hexagonal number.

    Raises:
        ValueError: If n is not a positive integer.
    """
    if not isinstance(n, int) or n <= 0:
        raise ValueError("n must be a positive integer")

    return n * (2 * n - 1)


# Test the function
assert hexagonal_num(10) == 190
