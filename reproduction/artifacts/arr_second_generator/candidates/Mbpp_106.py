def add_lists(test_list, test_tup):
    """
    This function appends the given list to the given tuple.
    
    Args:
        test_list (list): The list to be appended.
        test_tup (tuple): The tuple to which the list will be appended.
    
    Returns:
        tuple: The resulting tuple after appending the list.
    """
    # Convert the tuple to a list to allow appending
    list_from_tup = list(test_tup)
    
    # Extend the list with the elements from the given list
    list_from_tup.extend(test_list)
    
    # Convert the list back to a tuple and return it
    return tuple(list_from_tup)

# Test the function
assert add_lists([5, 6, 7], (9, 10)) == (9, 10, 5, 6, 7)
