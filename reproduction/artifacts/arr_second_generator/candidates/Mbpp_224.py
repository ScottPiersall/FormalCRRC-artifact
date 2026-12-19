def count_Set_Bits(n):
    """
    This function counts the number of set bits (binary digits with value 1) in a given number.

    Args:
        n (int): The number to count set bits in.

    Returns:
        int: The number of set bits in the given number.

    Raises:
        TypeError: If the input is not an integer.
    """
    if not isinstance(n, int):
        raise TypeError("Input must be an integer.")

    # Convert the number to binary and remove the '0b' prefix
    binary = bin(n)[2:]
    
    # Use a generator expression to count the number of '1' characters in the binary string
    return sum(1 for bit in binary if bit == '1')

# Test the function
assert count_Set_Bits(2) == 1
assert count_Set_Bits(5) == 2
assert count_Set_Bits(7) == 3
assert count_Set_Bits(10) == 2
