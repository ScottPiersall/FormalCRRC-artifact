def Find_Max_Length(lst):
    """
    This function finds the length of the longest sublist in a given list of lists.

    Args:
        lst (list): A list of lists.

    Returns:
        int: The length of the longest sublist.

    Raises:
        ValueError: If the input list is empty.
    """
    if not lst:
        raise ValueError("Input list is empty")

    max_length = 0
    for sublist in lst:
        max_length = max(max_length, len(sublist))

    return max_length

# Test the function
assert Find_Max_Length([[1],[1,4],[5,6,7,8]]) == 4
