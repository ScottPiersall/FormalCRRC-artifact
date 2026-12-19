def drop_empty(dict1):
    """
    This function drops empty items from a given dictionary.
    
    Args:
        dict1 (dict): The input dictionary.
    
    Returns:
        dict: A new dictionary with empty items removed.
    """
    return {key: value for key, value in dict1.items() if value is not None}

# Test the function
assert drop_empty({'c1': 'Red', 'c2': 'Green', 'c3': None}) == {'c1': 'Red', 'c2': 'Green'}
