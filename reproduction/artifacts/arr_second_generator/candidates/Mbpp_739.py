def find_Index(n):
    """
    This function finds the index of the smallest triangular number with n digits.

    Args:
        n (int): The number of digits in the triangular number.

    Returns:
        int: The index of the smallest triangular number with n digits.
    """
    # Initialize the index and the triangular number
    i = 1
    triangular_num = 1

    # Loop until we find a triangular number with n digits
    while len(str(triangular_num)) < n:
        i += 1
        triangular_num = i * (i + 1) // 2

    return i - 1

# Test the function
assert find_Index(2) == 4
