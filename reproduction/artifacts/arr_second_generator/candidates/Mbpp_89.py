def closest_num(N):
    """
    This function finds the closest smaller number than the given number N.
    
    Args:
        N (int): The input number.
    
    Returns:
        int: The closest smaller number to N.
    """
    # Check if N is an integer
    if not isinstance(N, int):
        raise TypeError("Input must be an integer.")
    
    # If N is 0, return -1 as there is no smaller number
    if N == 0:
        return -1
    
    # Use integer division to find the closest smaller number
    return N - 1

# Test the function
assert closest_num(11) == 10
assert closest_num(0) == -1
assert closest_num(-5) == -6
