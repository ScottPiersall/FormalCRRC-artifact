def sequential_search(dlist, item):
    """
    Searches for an element in a list using sequential search algorithm.

    Args:
        dlist (list): The list to search in.
        item: The element to search for.

    Returns:
        tuple: A tuple containing a boolean indicating if the element is in the list
               and the index position of the element (or -1 if the element is not found).
    """
    for i, x in enumerate(dlist):
        if x == item:
            return (True, i)
    return (False, -1)

# Test the function
assert sequential_search([11,23,58,31,56,77,43,12,65,19],31) == (True, 3)
