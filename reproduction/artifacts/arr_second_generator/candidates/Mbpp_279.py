def is_num_decagonal(n):
    """
    Calculate the nth decagonal number.

    A decagonal number or star number is a figurate number that represents a decagon,
    a polygon with 10 sides. The nth decagonal number is the number of dots in a
    decagon with n dots on its perimeter and 1 dot at its center.

    Args:
        n (int): The position of the decagonal number.

    Returns:
        int: The nth decagonal number.

    Example:
        >>> is_num_decagonal(3)
        27
    """
    if not isinstance(n, int) or n < 1:
        raise ValueError("Input must be a positive integer.")

    # The formula for the nth decagonal number is (5*n^2 - 5*n + 2).
    return 5 * n**2 - 5 * n + 2

# Test the function
assert is_num_decagonal(3) == 27
print("All tests passed.")
