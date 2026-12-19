def flatten_list(list1):
    """
    This function takes a nested list as input and returns a flattened list.
    
    Args:
        list1 (list): A list that may contain nested lists.
    
    Returns:
        list: A flattened list containing all elements from the input list.
    """
    flat_list = []
    for item in list1:
        # If the item is a list, recursively call the function to flatten it
        if isinstance(item, list):
            flat_list.extend(flatten_list(item))
        else:
            # If the item is not a list, add it to the flat list
            flat_list.append(item)
    return flat_list

# Test the function
assert flatten_list([0, 10, [20, 30], 40, 50, [60, 70, 80], [90, 100, 110, 120]]) == [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120]
