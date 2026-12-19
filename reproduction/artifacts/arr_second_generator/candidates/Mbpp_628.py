def replace_spaces(string):
    """
    Replace all spaces in the given string with '%20'.

    Args:
        string (str): The input string.

    Returns:
        str: The string with all spaces replaced with '%20'.
    """
    return string.replace(' ', '%20')

# Test the function
assert replace_spaces("My Name is Dawood") == 'My%20Name%20is%20Dawood'
