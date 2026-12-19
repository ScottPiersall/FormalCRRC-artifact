def count(lst):
    """
    This function counts the number of True booleans in a given list.

    Args:
        lst (list): A list containing boolean values.

    Returns:
        int: The number of True booleans in the list.

    Raises:
        TypeError: If the input is not a list.
        ValueError: If the list contains non-boolean values.
    """
    if not isinstance(lst, list):
        raise TypeError("Input must be a list.")
    if not all(isinstance(x, bool) for x in lst):
        raise ValueError("List must only contain boolean values.")
    return lst.count(True)

# Test the function
assert count([True, False, True]) == 2
assert count([True, True, True]) == 3
assert count([False, False, False]) == 0
