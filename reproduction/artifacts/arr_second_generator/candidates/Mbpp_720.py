def add_dict_to_tuple(test_tup, test_dict):
    """
    This function adds a dictionary to a given tuple and returns the resulting tuple.
    
    Args:
        test_tup (tuple): The input tuple.
        test_dict (dict): The dictionary to be added to the tuple.
    
    Returns:
        tuple: A new tuple containing the original tuple and the dictionary.
    """
    # Check if the input is a tuple and a dictionary
    if not isinstance(test_tup, tuple) or not isinstance(test_dict, dict):
        raise TypeError("Input must be a tuple and a dictionary.")
    
    # Add the dictionary to the tuple
    # We use the + operator to concatenate the two sequences
    # The result is a new tuple containing all elements from both the original tuple and the dictionary
    result = test_tup + (test_dict,)
    
    return result

# Test the function
assert add_dict_to_tuple((4, 5, 6), {"MSAM" : 1, "is" : 2, "best" : 3} ) == (4, 5, 6, {'MSAM': 1, 'is': 2, 'best': 3})
