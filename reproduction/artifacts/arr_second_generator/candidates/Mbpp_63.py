def max_difference(test_list):
    """
    This function calculates the maximum difference between available pairs in the given tuple list.
    
    Args:
        test_list (list): A list of tuples, where each tuple contains two integers.
    
    Returns:
        int: The maximum difference between available pairs.
    """
    
    # Initialize the maximum difference as negative infinity
    max_diff = float('-inf')
    
    # Iterate over each pair in the list
    for pair in test_list:
        # Calculate the absolute difference between the two numbers in the pair
        diff = abs(pair[0] - pair[1])
        
        # Update the maximum difference if the current difference is larger
        max_diff = max(max_diff, diff)
    
    # Return the maximum difference found
    return max_diff

# Test the function
assert max_difference([(3, 5), (1, 7), (10, 3), (1, 2)]) == 7
