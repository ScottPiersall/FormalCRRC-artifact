def pack_consecutive_duplicates(list1):
    """
    This function packs consecutive duplicates of a given list elements into sublists.

    Args:
        list1 (list): The input list.

    Returns:
        list: A list of sublists where consecutive duplicates are packed together.
    """
    result = []
    current_sublist = []
    
    for element in list1:
        if not current_sublist or element != current_sublist[-1]:
            # If the current sublist is not empty or the current element is different from the last element in the current sublist,
            # append the current sublist to the result and start a new sublist with the current element.
            if current_sublist:
                result.append(current_sublist)
            current_sublist = [element]
        else:
            # If the current element is the same as the last element in the current sublist, append it to the current sublist.
            current_sublist.append(element)
    
    # Append the last sublist to the result.
    if current_sublist:
        result.append(current_sublist)
    
    return result

# Test the function
assert pack_consecutive_duplicates([0, 0, 1, 2, 3, 4, 4, 5, 6, 6, 6, 7, 8, 9, 4, 4]) == [[0, 0], [1], [2], [3], [4, 4], [5], [6, 6, 6], [7], [8], [9], [4, 4]]
