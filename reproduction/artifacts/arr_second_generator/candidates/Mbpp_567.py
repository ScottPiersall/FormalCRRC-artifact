def issort_list(list1):
    """
    Checks whether a specified list is sorted in ascending order.

    Args:
        list1 (list): The list to be checked.

    Returns:
        bool: True if the list is sorted, False otherwise.
    """
    return list1 == sorted(list1)


# Test the function
assert issort_list([1,2,4,6,8,10,12,14,16,17])
assert not issort_list([1,2,4,6,8,10,12,14,16,18])
