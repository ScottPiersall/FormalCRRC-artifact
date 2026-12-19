def first_Digit(n):
    """
    This function finds the first digit of a given number.

    Args:
        n (int): The input number.

    Returns:
        int: The first digit of the number.

    Raises:
        ValueError: If the input number is negative or zero.
    """
    if n < 0 or n == 0:
        raise ValueError("Input number must be positive.")
    return int(str(n)[0])

# Test the function
assert first_Digit(123) == 1
assert first_Digit(456) == 4
assert first_Digit(789) == 7
assert first_Digit(0) == ValueError
try:
    first_Digit(0)
except ValueError as e:
    print(e)
