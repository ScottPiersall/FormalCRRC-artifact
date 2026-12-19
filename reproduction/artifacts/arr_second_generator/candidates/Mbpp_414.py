def overlapping(list1, list2):
    """
    Check if any value in list1 exists in list2.

    Args:
        list1 (list): The list to check.
        list2 (list): The list to check against.

    Returns:
        bool: True if any value in list1 exists in list2, False otherwise.
    """
    return any(value in list2 for value in list1)

# Test the function
assert not overlapping([1,2,3,4,5],[6,7,8,9])
