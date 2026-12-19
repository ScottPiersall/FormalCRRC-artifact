def toggle_middle_bits(n):
    """
    This function toggles the middle bits of a given number, 
    leaving the first and last bits unchanged.

    Args:
        n (int): The input number.

    Returns:
        int: The number with middle bits toggled.
    """
    # Convert the number to binary and remove the '0b' prefix
    bin_n = bin(n)[2:]
    
    # Find the length of the binary string
    length = len(bin_n)
    
    # If the number has an even number of bits, 
    # we need to handle the middle two bits separately
    if length % 2 == 0:
        # Toggle the middle two bits
        middle_bits = bin_n[length // 2 - 1:length // 2 + 1]
        bin_n = bin_n[:length // 2 - 1] + '1' + bin_n[length // 2 + 1:]
    else:
        # Toggle the middle bit
        middle_bit = bin_n[length // 2]
        bin_n = bin_n[:length // 2] + '1' + bin_n[length // 2 + 1:]
    
    # Convert the binary string back to an integer
    result = int(bin_n, 2)
    
    return result

# Test the function
assert toggle_middle_bits(9) == 15
