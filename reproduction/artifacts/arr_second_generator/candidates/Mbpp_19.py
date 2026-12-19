def test_duplicate(arraynums):
    """
    This function checks if a given array of integers contains any duplicate element.

    Args:
        arraynums (list): A list of integers.

    Returns:
        bool: True if the array contains a duplicate element, False otherwise.
    """
    # Convert the list to a set to remove duplicates and compare the lengths
    return len(arraynums) != len(set(arraynums))

# Test the function
assert not test_duplicate([1,2,3,4,5])
assert test_duplicate([1,2,2,4,5])
