def unique_Element(arr):
    """
    This function checks whether a list of numbers contains only one distinct element or not.

    Args:
        arr (list): A list of numbers.

    Returns:
        bool: True if the list contains only one distinct element, False otherwise.
    """
    return len(set(arr)) == 1

# Test cases
assert unique_Element([1,1,1])
assert unique_Element([5])
assert not unique_Element([1,2,2])
assert not unique_Element([1,2,3])
