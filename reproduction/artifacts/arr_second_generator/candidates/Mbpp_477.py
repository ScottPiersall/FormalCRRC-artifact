def is_lower(string):
    """
    This function converts the given string to lower case.

    Args:
        string (str): The input string to be converted.

    Returns:
        str: The lower case version of the input string.

    Example:
        >>> is_lower("InValid")
        'invalid'
    """
    return string.lower()

# Test the function
assert is_lower("InValid") == "invalid"
print(is_lower("HelloWorld"))
print(is_lower("Python"))
