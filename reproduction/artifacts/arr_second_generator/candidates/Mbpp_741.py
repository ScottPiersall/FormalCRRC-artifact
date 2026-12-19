def all_Characters_Same(s):
    """
    Checks whether all characters in a string are the same.

    Args:
        s (str): The input string.

    Returns:
        bool: True if all characters are the same, False otherwise.
    """
    return len(set(s)) == 1

# Test the function
assert not all_Characters_Same("python")
