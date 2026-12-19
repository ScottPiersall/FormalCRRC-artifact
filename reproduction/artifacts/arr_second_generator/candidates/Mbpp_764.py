def number_ctr(s):
    """
    Counts the number of digits in a given string.

    Args:
        s (str): The input string.

    Returns:
        int: The number of digits in the string.

    Example:
        >>> number_ctr('program2bedone')
        1
    """
    return sum(c.isdigit() for c in s)

# Test the function
assert number_ctr('program2bedone') == 1
