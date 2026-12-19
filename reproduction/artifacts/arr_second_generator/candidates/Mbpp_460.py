def Extract(lst):
    """
    This function takes a list of lists as input and returns a new list containing the first element of each sublist.

    Args:
        lst (list): A list of lists.

    Returns:
        list: A list containing the first element of each sublist.

    Raises:
        ValueError: If the input list is empty.
    """
    if not lst:
        raise ValueError("Input list is empty")

    return [sublist[0] for sublist in lst]

# Test the function
assert Extract([[1, 2], [3, 4, 5], [6, 7, 8, 9]]) == [1, 3, 6]
