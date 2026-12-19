def test_three_equal(x, y, z):
    """
    This function counts the number of equal numbers from three given integers.

    Args:
        x (int): The first integer.
        y (int): The second integer.
        z (int): The third integer.

    Returns:
        int: The number of equal numbers.
    """
    # Use the built-in count method of lists to count the number of equal numbers
    # Convert the integers to a list and use the count method
    # The list will contain the three integers
    # The count method will return the number of equal numbers
    return [x, y, z].count(x)

# Test the function
assert test_three_equal(1, 1, 1) == 3
assert test_three_equal(1, 2, 3) == 1
assert test_three_equal(4, 4, 4) == 3
assert test_three_equal(5, 5, 5) == 3
assert test_three_equal(6, 7, 8) == 0
