def frequency(a, x):
    """
    This function counts the number of occurrences of a number in a given list.

    Args:
        a (list): The list to search in.
        x: The number to search for.

    Returns:
        int: The number of occurrences of x in a.
    """
    return a.count(x)

# Test the function
assert frequency([1,2,3], 4) == 0
assert frequency([1,2,2,3], 2) == 2
assert frequency([1,1,1,1], 1) == 4
