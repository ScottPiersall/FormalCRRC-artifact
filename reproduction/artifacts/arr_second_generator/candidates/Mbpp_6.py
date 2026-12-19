def differ_At_One_Bit_Pos(a: int, b: int) -> bool:
    """
    This function checks whether two numbers differ at one bit position only or not.

    Args:
        a (int): The first number.
        b (int): The second number.

    Returns:
        bool: True if the numbers differ at one bit position only, False otherwise.
    """
    # Calculate the bitwise XOR of a and b
    xor_result = a ^ b
    
    # If the XOR result is 0, it means the numbers differ at no bit position
    if xor_result == 0:
        return False
    
    # Initialize a counter to count the number of 1's in the XOR result
    count = 0
    
    # While the XOR result is not 0
    while xor_result:
        # Increment the counter if the least significant bit of the XOR result is 1
        count += xor_result & 1
        
        # Right shift the XOR result by 1 bit
        xor_result >>= 1
    
    # If the counter is 1, it means the numbers differ at one bit position only
    return count == 1

# Test the function
assert differ_At_One_Bit_Pos(13, 9)
assert differ_At_One_Bit_Pos(7, 10)
assert not differ_At_One_Bit_Pos(15, 16)
