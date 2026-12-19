def cummulative_sum(test_list):
    """
    This function calculates the cumulative sum of all the values present in the given tuple list.
    
    Args:
        test_list (list): A list of tuples containing integers.
    
    Returns:
        int: The cumulative sum of all the values in the tuple list.
    """
    # Initialize the cumulative sum to 0
    cumulative_sum = 0
    
    # Iterate over each tuple in the list
    for tup in test_list:
        # Iterate over each value in the tuple
        for val in tup:
            # Add the value to the cumulative sum
            cumulative_sum += val
    
    # Return the cumulative sum
    return cumulative_sum

# Test the function
assert cummulative_sum([(1, 3), (5, 6, 7), (2, 6)]) == 30
