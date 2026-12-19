def rotate_right(l, m):
    """
    Rotate a given list by a specified number of items to the right direction.

    Args:
        l (list): The input list to be rotated.
        m (int): The number of items to rotate the list by.

    Returns:
        list: The rotated list.
    """
    # Check if the list is empty
    if not l:
        return l
    
    # Calculate the effective number of items to rotate, considering the length of the list
    m = m % len(l)
    
    # Split the list into two parts: the last 'm' items and the rest
    last_m_items = l[-m:]
    rest_of_list = l[:-m]
    
    # Combine the two parts in reverse order to get the rotated list
    rotated_list = last_m_items + rest_of_list
    
    return rotated_list

# Test the function
assert rotate_right([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 3) == [8, 9, 10, 1, 2, 3, 4, 5, 6, 7]
