def is_Sum_Of_Powers_Of_Two(n):
    """
    Checks whether the given number can be represented as sum of non-zero powers of 2 or not.

    Args:
        n (int): The number to check.

    Returns:
        bool: True if the number can be represented as sum of non-zero powers of 2, False otherwise.
    """
    # Convert the number to binary and remove the '0b' prefix
    binary = bin(n)[2:]
    
    # Check if the binary representation contains any '0's
    return '0' not in binary

# Test the function
assert is_Sum_Of_Powers_Of_Two(10)
assert is_Sum_Of_Powers_Of_Two(7)
assert not is_Sum_Of_Powers_Of_Two(3)
