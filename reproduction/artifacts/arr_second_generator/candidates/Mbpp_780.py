def find_combinations(test_list):
    """
    This function finds all possible combinations of sums with tuples in the given tuple list.
    
    Args:
        test_list (list): A list of tuples, where each tuple contains two numbers.
    
    Returns:
        list: A list of tuples, where each tuple contains the sum of two numbers from the input list.
    """
    
    # Initialize an empty list to store the combinations
    combinations = []
    
    # Iterate over the input list
    for i in range(len(test_list)):
        # Iterate over the input list again to find all possible pairs
        for j in range(len(test_list)):
            # Skip the same pair
            if i == j:
                continue
            # Calculate the sum of the current pair
            combination = (test_list[i][0] + test_list[j][0], test_list[i][1] + test_list[j][1])
            # Add the combination to the list
            combinations.append(combination)
    
    # Return the list of combinations
    return combinations

# Test the function
assert find_combinations([(2, 4), (6, 7), (5, 1), (6, 10)]) == [(8, 11), (7, 5), (8, 14), (11, 8), (12, 17), (11, 11)]
