def check_none(test_tup):
    """
    This function checks if the given tuple has any None value or not.

    Args:
        test_tup (tuple): The input tuple to be checked.

    Returns:
        bool: True if the tuple contains None, False otherwise.
    """
    return any(test_tup) and None in test_tup

# Test the function
assert check_none((10, 4, 5, 6, None))
assert check_none((10, 4, 5, 6)) == False
assert check_none(()) == False
