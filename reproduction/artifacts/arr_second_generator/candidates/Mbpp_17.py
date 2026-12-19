def square_perimeter(a):
    """
    Calculate the perimeter of a square given its side length.

    Args:
        a (float): The side length of the square.

    Returns:
        float: The perimeter of the square.

    Raises:
        ValueError: If the side length is negative.
    """
    if a < 0:
        raise ValueError("Side length cannot be negative.")
    return 4 * a

# Test the function
assert square_perimeter(10) == 40
