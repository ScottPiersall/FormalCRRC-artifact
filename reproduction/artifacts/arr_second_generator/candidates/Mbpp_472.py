def check_Consecutive(l):
    """
    This function checks whether the given list contains consecutive numbers or not.

    Args:
        l (list): A list of integers.

    Returns:
        bool: True if the list contains consecutive numbers, False otherwise.
    """
    # Check if the list is empty or contains only one element
    if len(l) < 2:
        return True  # An empty list or a list with one element is considered to have consecutive numbers

    # Sort the list in ascending order
    l.sort()

    # Check if the difference between each pair of adjacent numbers is 1
    for i in range(len(l) - 1):
        if l[i + 1] - l[i] != 1:
            return False  # If the difference is not 1, the list does not contain consecutive numbers

    return True  # If the function has not returned False, the list contains consecutive numbers


# Test the function
assert check_Consecutive([1, 2, 3, 4, 5])
assert check_Consecutive([10, 11, 12, 13, 14])
assert not check_Consecutive([1, 3, 5, 7, 9])
assert not check_Consecutive([1, 2, 4, 5, 6])
assert check_Consecutive([5])
assert check_Consecutive([])
