def max_val(listval):
    """
    This function finds the maximum value in a given heterogeneous list.
    
    Args:
        listval (list): A list containing elements of different data types.
    
    Returns:
        The maximum value in the list. If the list is empty, it returns None.
    """
    if not listval:
        return None
    return max(listval)

# Test the function
assert max_val(['Python', 3, 2, 4, 5, 'version']) == 5
assert max_val([]) is None
assert max_val([1, 2, 3, 4, 5]) == 5
assert max_val(['a', 'b', 'c', 'd', 'e']) == 'e'
