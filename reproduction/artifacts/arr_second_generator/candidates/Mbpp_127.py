def multiply_int(x, y):
    """
    This function multiplies two integers.

    Args:
        x (int): The first integer.
        y (int): The second integer.

    Returns:
        int: The product of x and y.

    Raises:
        TypeError: If either x or y is not an integer.
    """
    if not isinstance(x, int) or not isinstance(y, int):
        raise TypeError("Both inputs must be integers.")
    return x * y

# Test the function
assert multiply_int(10, 20) == 200
