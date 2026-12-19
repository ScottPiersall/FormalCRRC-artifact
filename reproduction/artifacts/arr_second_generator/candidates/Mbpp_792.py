def count_list(input_list):
    """
    This function counts the number of lists in a given list of lists.

    Args:
        input_list (list): A list containing lists.

    Returns:
        int: The number of lists in the input list.

    Example:
        >>> count_list([[1, 3], [5, 7], [9, 11], [13, 15, 17]])
        4
    """
    return len(input_list)


# Test the function
assert count_list([[1, 3], [5, 7], [9, 11], [13, 15, 17]]) == 4
