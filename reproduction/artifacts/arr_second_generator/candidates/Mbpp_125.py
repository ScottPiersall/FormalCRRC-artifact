def find_length(string):
    """
    This function finds the maximum difference between the number of 0s and number of 1s 
    in any sub-string of the given binary string.

    Args:
        string (str): A binary string containing only 0s and 1s.

    Returns:
        int: The maximum difference between the number of 0s and number of 1s in any sub-string.
    """
    max_diff = 0  # Initialize the maximum difference
    current_diff = 0  # Initialize the current difference
    count_ones = 0  # Initialize the count of 1s
    count_zeros = 0  # Initialize the count of 0s

    for char in string:
        if char == '0':
            count_zeros += 1
        else:
            count_ones += 1
        
        # Update the current difference
        current_diff = abs(count_ones - count_zeros)
        
        # Update the maximum difference
        max_diff = max(max_diff, current_diff)

    return max_diff

# Test the function
assert find_length("11000010001") == 6
