def left_rotate(n, d):
    """
    Rotate the bits of a 32-bit number to the left by d bits.

    Args:
        n (int): The number to rotate.
        d (int): The number of bits to rotate.

    Returns:
        int: The rotated number.
    """
    # Ensure the number is 32 bits
    n = n & 0xFFFFFFFF
    
    # Calculate the effective number of bits to rotate
    # This is done by taking the modulus of d with 32
    # This is because rotating by 32 bits is the same as not rotating at all
    d = d % 32
    
    # Shift the bits to the left by d places
    # This is done by multiplying n by 2^d
    # We use the left shift operator (<<) to do this
    n = n << d
    
    # Shift the bits that have been shifted out of the 32-bit range back in
    # This is done by taking the bitwise AND of n with 0xFFFFFFFF
    # This ensures that n is still a 32-bit number
    n = n & 0xFFFFFFFF
    
    # Return the rotated number
    return n

# Test the function
assert left_rotate(16, 2) == 64
