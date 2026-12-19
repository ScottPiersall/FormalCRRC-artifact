def Find_Min_Length(lst):
    """
    This function finds the length of the smallest list in a list of lists.

    Args:
        lst (list): A list of lists.

    Returns:
        int: The length of the smallest list.

    Raises:
        ValueError: If the input list is empty.
    """
    if not lst:
        raise ValueError("Input list is empty")

    return min(len(sublist) for sublist in lst)

# Test the function
assert Find_Min_Length([[1],[1,2]]) == 1
assert Find_Min_Length([[1,2,3],[1,2],[1]]) == 1
assert Find_Min_Length([])  # This should raise a ValueError
try:
    Find_Min_Length([])
    assert False, "Expected ValueError to be raised"
except ValueError as e:
    assert str(e) == "Input list is empty"
