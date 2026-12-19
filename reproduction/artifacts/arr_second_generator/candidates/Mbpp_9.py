def find_Rotations(s):
    """
    This function finds the minimum number of rotations (greater than 0) required to get the same string.
    
    Args:
        s (str): The input string.
    
    Returns:
        int: The minimum number of rotations required.
    """
    # If the string is empty, return 0
    if len(s) == 0:
        return 0
    
    # Initialize the minimum number of rotations to infinity
    min_rotations = float('inf')
    
    # Iterate over the string
    for i in range(1, len(s)):
        # Rotate the string by i positions
        rotated_s = s[i:] + s[:i]
        
        # If the rotated string is equal to the original string, update the minimum number of rotations
        if rotated_s == s:
            min_rotations = min(min_rotations, i)
    
    # If no rotation is found, return the length of the string
    if min_rotations == float('inf'):
        return len(s)
    
    # Return the minimum number of rotations
    return min_rotations

# Test the function
assert find_Rotations("aaaa") == 1
