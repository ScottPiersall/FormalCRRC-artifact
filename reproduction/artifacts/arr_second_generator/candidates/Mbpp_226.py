def odd_values_string(str1):
    """
    This function removes the characters at odd index values from a given string.

    Args:
        str1 (str): The input string.

    Returns:
        str: The string with characters at odd index values removed.
    """
    return ''.join([char for i, char in enumerate(str1) if i % 2 == 0])

# Test the function
assert odd_values_string('abcdef') == 'ace'
