def Find_Min(lst):
    """
    This function finds the sublist with the minimum length in a given list of lists.

    Args:
        lst (list): A list of lists.

    Returns:
        list: The sublist with the minimum length.

    Raises:
        ValueError: If the input list is empty.
    """
    if not lst:
        raise ValueError("Input list is empty")

    return min(lst, key=len)

# Test the function
assert Find_Min([[1],[1,2],[1,2,3]]) == [1]
assert Find_Min([[1,2,3],[4,5,6],[7,8,9]]) == [1,2,3]
assert Find_Min([])  # This should raise a ValueError
try:
    Find_Min([])
except ValueError as e:
    print(e)  # Output: Input list is empty
