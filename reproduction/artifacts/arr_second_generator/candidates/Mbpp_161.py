def remove_elements(list1, list2):
    """
    This function removes all elements from list1 that are present in list2.

    Args:
        list1 (list): The original list from which elements will be removed.
        list2 (list): The list containing elements to be removed from list1.

    Returns:
        list: A new list containing elements from list1 that are not present in list2.
    """
    # Convert list2 to a set for efficient lookups
    set2 = set(list2)
    
    # Use a list comprehension to create a new list with elements from list1 that are not in set2
    return [element for element in list1 if element not in set2]

# Test the function
assert remove_elements([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], [2, 4, 6, 8]) == [1, 3, 5, 7, 9, 10]
