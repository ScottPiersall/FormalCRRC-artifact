def find_Parity(x):
    """
    This function checks whether the parity of a given number is odd.

    Args:
        x (int): The number to check.

    Returns:
        bool: True if the parity of the number is odd, False otherwise.
    """
    return x % 2 != 0

# Test the function
assert not find_Parity(12)
assert find_Parity(11)
