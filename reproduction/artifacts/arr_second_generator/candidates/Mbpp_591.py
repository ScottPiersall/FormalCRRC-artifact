def swap_List(newList):
    """
    This function swaps the first and last elements in a given list.
    
    Args:
        newList (list): The input list.
    
    Returns:
        list: The list with the first and last elements swapped.
    """
    
    # Check if the list has at least two elements
    if len(newList) >= 2:
        # Use tuple packing and unpacking to swap the first and last elements
        newList[0], newList[-1] = newList[-1], newList[0]
    
    # Return the modified list
    return newList

# Test the function
assert swap_List([12, 35, 9, 56, 24]) == [24, 35, 9, 56, 12]
