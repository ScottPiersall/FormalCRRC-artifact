def is_Diff(n):
    """
    Checks if a number is divisible by 11.

    Args:
        n (int): The number to check.

    Returns:
        bool: True if the number is divisible by 11, False otherwise.
    """
    # Convert the number to a string to easily access each digit
    str_n = str(n)
    
    # Initialize the difference between the sum of digits at even positions and the sum of digits at odd positions
    diff = 0
    
    # Iterate over the digits in the number
    for i in range(len(str_n)):
        # Convert the digit back to an integer
        digit = int(str_n[i])
        
        # If the position is even, add the digit to the sum
        if i % 2 == 0:
            diff += digit
        # If the position is odd, subtract the digit from the sum
        else:
            diff -= digit
    
    # Return True if the difference is 0 or a multiple of 11, False otherwise
    return diff % 11 == 0

# Test the function
assert not is_Diff(12345)
