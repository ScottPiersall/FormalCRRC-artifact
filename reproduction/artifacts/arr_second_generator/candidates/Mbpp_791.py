def remove_nested(test_tup):
    """
    This function removes all nested tuples from the given tuple.
    
    Args:
        test_tup (tuple): The input tuple that may contain nested tuples.
    
    Returns:
        tuple: A new tuple with all nested tuples removed.
    """
    result = []
    for item in test_tup:
        if isinstance(item, tuple):
            # If the item is a tuple, recursively call the function on it
            result.extend(remove_nested(item))
        else:
            # If the item is not a tuple, add it to the result list
            result.append(item)
    return tuple(result)

# Test the function
assert remove_nested((1, 5, 7, (4, 6), 10)) == (1, 5, 7, 10)
