def last_Digit(n):
    """
    This function returns the last digit of a given number.

    Args:
        n (int): The input number.

    Returns:
        int: The last digit of the input number.

    Raises:
        TypeError: If the input is not an integer.
    """
    if not isinstance(n, int):
        raise TypeError("Input must be an integer.")
    return n % 10

# Test the function
assert last_Digit(123) == 3
assert last_Digit(456) == 6
assert last_Digit(789) == 9
