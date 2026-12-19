def list_tuple(listx):
    """
    This function takes a list as input and returns a tuple.
    
    Args:
        listx (list): The input list to be converted to a tuple.
    
    Returns:
        tuple: A tuple containing the elements of the input list.
    """
    return tuple(listx)

# Test the function
assert list_tuple([5, 10, 7, 4, 15, 3]) == (5, 10, 7, 4, 15, 3)
