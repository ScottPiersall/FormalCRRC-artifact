def string_to_tuple(str1):
    """
    This function takes a string as input, removes spaces and other whitespace characters, 
    and returns a tuple of characters in the order they appeared in the string.

    Args:
        str1 (str): The input string.

    Returns:
        tuple: A tuple of characters from the input string.
    """
    return tuple(c for c in str1 if not c.isspace())

# Test the function
assert string_to_tuple("python 3.0") == ('p', 'y', 't', 'h', 'o', 'n', '3', '.', '0')
