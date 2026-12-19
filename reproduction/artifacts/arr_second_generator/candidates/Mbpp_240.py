def replace_list(list1, list2):
    """
    Replaces the last element of the first list with the elements of the second list.

    Args:
        list1 (list): The list whose last element will be replaced.
        list2 (list): The list whose elements will replace the last element of list1.

    Returns:
        list: The modified list1 with the last element replaced by the elements of list2.
    """
    # Check if list1 has at least two elements
    if len(list1) < 2:
        raise ValueError("list1 must have at least two elements")

    # Replace the last element of list1 with the elements of list2
    list1[-1:] = list2

    return list1

# Test the function
assert replace_list([1, 3, 5, 7, 9, 10], [2, 4, 6, 8]) == [1, 3, 5, 7, 9, 2, 4, 6, 8]
