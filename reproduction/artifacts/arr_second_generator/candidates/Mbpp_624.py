def is_upper(string):
    """
    This function converts a given string to uppercase.

    Args:
        string (str): The input string to be converted.

    Returns:
        str: The uppercase version of the input string.

    Example:
        >>> is_upper("person")
        'PERSON'
    """
    return string.upper()

# Test the function
assert is_upper("person") == "PERSON"
print(is_upper("hello world"))
