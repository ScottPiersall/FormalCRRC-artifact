def set_left_most_unset_bit(n):
    """
    Sets the left most unset bit in a given integer.

    Args:
        n (int): The input integer.

    Returns:
        int: The integer with the left most unset bit set.
    """
    # Use bitwise XOR operation with the number and the number minus one
    # This will set the left most unset bit to 1
    return n | (n - 1)

# Test the function
assert set_left_most_unset_bit(10) == 14
