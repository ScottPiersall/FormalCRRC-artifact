def even_bit_set_number(n):
    """
    This function sets all even bits of a given number.
    
    Args:
        n (int): The input number.
    
    Returns:
        int: The number with all even bits set.
    """
    # Use bitwise OR operation with a mask that has all even bits set
    mask = (1 << 1) - 1  # 1, 2, 4, 8, 16, 32, 64, 128
    return n | mask

# Test the function
assert even_bit_set_number(10) == 10
print("All tests passed.")
