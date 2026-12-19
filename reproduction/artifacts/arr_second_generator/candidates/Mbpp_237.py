def check_occurences(test_list):
    """
    This function takes a list of tuples, normalizes each tuple by sorting its elements, 
    and returns a dictionary mapping each unique normalized tuple to the number of times it occurs in the list.

    Args:
        test_list (list): A list of tuples.

    Returns:
        dict: A dictionary where keys are the normalized tuples and values are their respective counts.
    """
    # Initialize an empty dictionary to store the count of each normalized tuple
    normalized_dict = {}

    # Iterate over each tuple in the input list
    for tup in test_list:
        # Normalize the tuple by sorting its elements
        normalized_tup = tuple(sorted(tup))
        
        # If the normalized tuple is already in the dictionary, increment its count
        if normalized_tup in normalized_dict:
            normalized_dict[normalized_tup] += 1
        # Otherwise, add the normalized tuple to the dictionary with a count of 1
        else:
            normalized_dict[normalized_tup] = 1

    # Return the dictionary of normalized tuples and their counts
    return normalized_dict

# Test the function
assert check_occurences([(3, 1), (1, 3), (2, 5), (5, 2), (6, 3)]) == {(1, 3): 2, (2, 5): 2, (3, 6): 1}
